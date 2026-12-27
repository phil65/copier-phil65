"""Project tasks."""

from typing import Literal

from duty import duty


type BumpType = Literal["major", "minor", "patch", "stable", "alpha", "beta", "rc"]


@duty(capture=False)
def build(ctx, *args: str):
    """Build a MkNodes page."""
    ctx.run(["uv", "run", "mknodes", "build", *args])


@duty(capture=False)
def serve(ctx, *args: str):
    """Serve a MkNodes page."""
    ctx.run(["uv", "run", "mknodes", "serve", *args])


@duty(capture=False)
def test(ctx, *args: str):
    """Run tests."""
    ctx.run(["uv", "run", "pytest", *args])


@duty(capture=False)
def clean(ctx):
    """Remove all files ignored by Git, except .env and .python-version."""
    ctx.run(["git", "clean", "-dfX", "-e", "!.env", "-e", "!.python-version"])


@duty(capture=False)
def update(ctx):
    """Update all environment packages using pip directly."""
    ctx.run("uv lock --upgrade")
    ctx.run("uv sync --all-extras")


@duty(capture=False)
def lint(ctx):
    """Lint the code and fix issues if possible."""
    ctx.run("uv run ruff check --fix --unsafe-fixes .")
    ctx.run("uv run ruff format .")
    ctx.run("uv run ty check")


@duty(capture=False)
def lint_check(ctx):
    """Lint the code."""
    ctx.run("uv run ruff check .")
    ctx.run("uv run ruff format --check .")
    ctx.run("uv run ty check")


@duty(capture=False)
def changelog(ctx, *args: str):
    """Write the whole release history to CHANGELOG.md (git-cliff, see cliff.toml)."""
    ctx.run(["uvx", "git-cliff", "--output", "CHANGELOG.md", *args])


@duty(capture=False)
def version(ctx, bump: BumpType, *extra: BumpType):
    """Release a new version with git operations. (major|minor|patch|stable|alpha|beta|rc)."""
    # Check for uncommitted changes
    result = ctx.run("git status --porcelain", capture="stdout")
    if result.strip():
        msg = "Cannot release with uncommitted changes. Please commit or stash first."
        raise RuntimeError(msg)

    # Read current version (stdout only: uv prints warnings to stderr)
    old_version = ctx.run("uv version --short", capture="stdout").strip()
    print(f"Current version: {old_version}")
    bump_args = [arg for part in (bump, *extra) for arg in ("--bump", part)]
    ctx.run(["uv", "version", *bump_args])
    new_version = ctx.run("uv version --short", capture="stdout").strip()
    print(f"New version: {new_version}")
    ctx.run("git add pyproject.toml")
    ctx.run(["git", "commit", "-m", f"chore: bump version {old_version} -> {new_version}"])

    # Create and push tag
    tag = f"v{new_version}"
    ctx.run(["git", "tag", tag])
    print(f"Created tag: {tag}")
