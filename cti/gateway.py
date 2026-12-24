"""In-process MCP host. No network listener or tool discovery from untrusted input."""

import asyncio
import json
from dataclasses import dataclass
from time import monotonic
from uuid import uuid4

from mcp.server.mcpserver import MCPServer

from cti.attack import TECH
from cti.evaluation import MODEL, rank
from cti.workflow import run

server = MCPServer("cti-local")
TOOLS = ("investigate", "technique")
if MODEL:
    TOOLS += ("model_select",)

    @server.tool()
    def model_select(query: str) -> str:
        """Select from local evidence with the configured loopback model."""
        return json.dumps(rank(query))


@server.tool()
def investigate(query: str) -> str:
    """Run the bounded local analyst workflow."""
    return json.dumps(run(query))


@server.tool()
def technique(query: str) -> str:
    """Return a single published Enterprise reference."""
    t = TECH[query]
    return json.dumps({"name": t["name"], "url": t["url"], "tactics": t["phases"]})


@dataclass(frozen=True)
class Request:
    tool: str
    query: str
    token: str
    expires: float


def propose(tool, query):
    if (
        tool not in TOOLS
        or not isinstance(query, str)
        or not 1 <= len(query.strip()) <= 500
        or len(query) > 500
    ):
        raise ValueError("Choose a supported tool and enter 1–500 characters.")
    if tool == "technique" and query not in TECH:
        raise ValueError("Supply an active technique ID such as T1486.")
    return Request(tool, query, uuid4().hex, monotonic() + 120)


async def invoke(req):
    async with asyncio.timeout(15):
        result = await server.call_tool(req.tool, {"query": req.query})
        if result.is_error:
            raise RuntimeError("Tool failed")
        return json.loads(result.content[0].text)


def decide(session, token, approve):
    req = session.pop("pending", None)
    if (
        not req
        or token != req.token
        or req.expires <= monotonic()
        or req.tool not in TOOLS
    ):
        raise PermissionError("Invalid or expired approval.")
    event = {"tool": req.tool, "status": "denied"}
    session["audit"] = (session.get("audit", []) + [event])[-50:]
    if approve is not True:
        return None
    event["status"] = "failed"
    output = asyncio.run(invoke(req))
    event["status"] = "completed"
    if "metrics" in output:
        event.update(output["metrics"])
    return output
