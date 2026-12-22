# Renaming the product

The product name lives only in `shared_brain/name.py`. The command name, the default brain folder (`~/.<name>`), its environment variable (`<NAME>_HOME`) and the markers around the tool blocks all derive from it.

A rename does not move an existing installation. To move one:

1. With the old version, run `<old name> uninstall`; it removes the old tool blocks and leaves the brain folder.
2. Install the new version.
3. Move the old brain folder to `~/.<new name>`, or point `<NEW NAME>_HOME` at it.
