"""Sorting proposal: generate one, compare it with the current layout, accept or discard it."""

from flask import Blueprint, redirect, render_template, request, url_for

from sleeve_shelf.shelving import proposal
from sleeve_shelf.web.context import get_store

blueprint = Blueprint("proposal", __name__, url_prefix="/proposal")


@blueprint.get("/")
def index():
    """The Sorting proposal screen."""
    return render_template("proposal/index.html", **proposal.proposal_overview(get_store()))


@blueprint.post("/generate")
def generate():
    """Make a new proposal, strict or calm: without that choice none is made."""
    choice = request.form.get("order")
    if choice not in ("strict", "calm"):
        return redirect(url_for("proposal.index", _anchor="make"))
    proposal.make_proposal(get_store(), calm=choice == "calm")
    return redirect(url_for("proposal.index"))


@blueprint.post("/accept")
def accept():
    """Make the proposal the current layout."""
    proposal.accept_proposal(get_store())
    return redirect(url_for("browse.browse"))


@blueprint.post("/discard")
def discard():
    """Throw the proposal away."""
    proposal.discard_proposal(get_store())
    return redirect(url_for("proposal.index"))
