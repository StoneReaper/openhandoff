# Releasing

1. Update `__version__` in `src/openhandoff/__init__.py`, `pyproject.toml`, `CHANGELOG.md`, and `CITATION.cff`.
2. Run the local checks:

   ```bash
   python -m pip install -e '.[dev]'
   python -m pytest -q
   python -m build
   ```

3. Commit the version change and push `main`.
4. Create an annotated tag and GitHub release:

   ```bash
   git tag vX.Y.Z
   git push origin vX.Y.Z
   gh release create vX.Y.Z --title "OpenHandoff X.Y.Z" --generate-notes
   ```

The `Release artifacts` workflow builds an sdist and wheel and uploads them to the matching GitHub release. Publishing to a package index should be configured separately with a trusted publisher and a reviewed release policy.
