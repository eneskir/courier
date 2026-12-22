"""The product name. Renaming the product means changing PRODUCT here and the docs; nothing else."""

PRODUCT = "courier"

COMMAND = PRODUCT
HOME_DIR_NAME = "." + PRODUCT
HOME_ENV = PRODUCT.upper() + "_HOME"
BLOCK_START = f"<!-- {PRODUCT}:start -->"
BLOCK_END = f"<!-- {PRODUCT}:end -->"
BLOCK_SUM = f"<!-- {PRODUCT}:sum"
