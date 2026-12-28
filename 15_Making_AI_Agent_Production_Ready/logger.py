import logging

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s"
)
#  logging.basicConfig(...)
# configures how our logs will be displayed.
# we can get something like:
# 2026-08-09 21:30:01 | INFO | Agent started


logger = logging.getLogger(__name__)

#  creates/retrieves a logger object
# named "agent" and stores it in the
# variable logger.
# We then use this object throughout our
# application:
# • logger.info("Agent started")
# • logger.warning("Something unexpected happened")
# • logger.error("Agent failed")
