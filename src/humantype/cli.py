"""CLI entry point for humantype."""

import sys

import click

from .core import Config, countdown, type_text


@click.command()
@click.argument("text", required=False)
@click.option("--wpm", default=65, show_default=True, help="Target words per minute.")
@click.option("--typo-rate", default=0.03, show_default=True, help="Typo probability per char (0.0 - 1.0).")
@click.option(
    "--backend",
    type=click.Choice(["pynput", "interception"]),
    default="pynput",
    show_default=True,
    help="Keystroke injection backend.",
)
@click.option("--delay", default=3.0, show_default=True, help="Seconds before typing starts.")
@click.option("--fatigue/--no-fatigue", default=True, show_default=True, help="Simulate typing fatigue.")
@click.option("--dry-run", is_flag=True, help="Print keystrokes instead of injecting them.")
def main(
    text: str | None,
    wpm: int,
    typo_rate: float,
    backend: str,
    delay: float,
    fatigue: bool,
    dry_run: bool,
) -> None:
    """Simulate human typing at the OS level.

    Pass text as an argument or pipe it via stdin:

    \b
        humantype "Hello, world!"
        echo "Hello, world!" | humantype
        cat essay.txt | humantype --wpm 80
    """
    # Read from stdin if no text argument
    if text is None:
        if sys.stdin.isatty():
            click.echo("Error: provide text as an argument or pipe via stdin.", err=True)
            raise SystemExit(1)
        text = sys.stdin.read()

    if not text:
        click.echo("Error: empty input.", err=True)
        raise SystemExit(1)

    # Load backend
    kb_backend = _load_backend(backend, dry_run)

    config = Config(
        wpm=wpm,
        typo_rate=typo_rate,
        fatigue=fatigue,
        start_delay=delay,
        dry_run=dry_run,
    )

    if dry_run:
        click.echo("== DRY RUN (no keystrokes injected) ==\n", err=True)
    else:
        click.echo(f"Backend: {backend} | WPM: {wpm} | Typos: {typo_rate:.0%}", err=True)
        countdown(config.start_delay)

    try:
        type_text(text, kb_backend, config)
    except KeyboardInterrupt:
        click.echo("\nInterrupted.", err=True)
    finally:
        if kb_backend:
            kb_backend.cleanup()

    if dry_run:
        click.echo(f"\n== {len(text)} chars processed ==", err=True)


def _load_backend(name: str, dry_run: bool):
    """Load the requested keystroke backend."""
    if dry_run:
        # Dry run doesn't need a real backend
        from .backends.base import KeyboardBackend

        class NoopBackend(KeyboardBackend):
            def press_key(self, key: str) -> None: pass
            def release_key(self, key: str) -> None: pass

        return NoopBackend()

    if name == "interception":
        try:
            from .backends.interception_backend import InterceptionBackend
            return InterceptionBackend()
        except ImportError:
            click.echo(
                "Warning: interception-python not installed. Falling back to pynput.",
                err=True,
            )

    from .backends.pynput_backend import PynputBackend
    return PynputBackend()
