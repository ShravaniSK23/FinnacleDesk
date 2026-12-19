"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. Accepts no fields."""
    pass


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    This tool takes no input. It returns the claims of the employee who is asking,
    identified by the system (never by the AI model).

    Returns: a JSON list of expense claims, newest first. Each claim has these fields:
    - claim_id: the claim identifier, for example "EXP-0033"
    - employee_id: the employee who submitted the claim
    - expense_date: date of the expense, YYYY-MM-DD format
    - vendor: where the expense occurred
    - category: expense type (meal, local_conveyance, client_entertainment)
    - amount: expense amount in rupees, formatted with ₹ symbol (for example "₹650")
    - status: claim status (pending, approved)
    - submitted_on: when the claim was submitted, YYYY-MM-DD format

    The list is empty if the employee has no claims.
    """
    # Step 4: Get and validate the asker
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    if asker_id is None:
        raise ValueError("Missing asker_id in request metadata")
    
    # Step 5: Load the CSV file
    claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    
    with open(claims_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        all_claims = list(reader)
    
    # Step 6: Filter and sort claims
    my_claims = [claim for claim in all_claims if claim["employee_id"] == asker_id]
    sorted_claims = sorted(my_claims, key=lambda c: c["submitted_on"], reverse=True)
    
    # Step 7: Format the claims
    formatted_claims = []
    for claim in sorted_claims:
        formatted_claims.append({
            "claim_id": claim["claim_id"],
            "employee_id": claim["employee_id"],
            "expense_date": claim["expense_date"],
            "vendor": claim["vendor"],
            "category": claim["category"],
            "amount": f"₹{claim['amount']}",
            "status": claim["status"],
            "submitted_on": claim["submitted_on"]
        })
    
    # Step 8: Return JSON
    return json.dumps(formatted_claims, ensure_ascii=False)

