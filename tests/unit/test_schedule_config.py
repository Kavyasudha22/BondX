
from bondx.conventions.schedule import (
    StubType,
    DateGenerationRule,
    BusinessDayConvention,
)


def test_stub_types_are_available():
    assert StubType.NONE.value == "none"
    assert StubType.SHORT_FIRST.value == "short_first"
    assert StubType.LONG_FIRST.value == "long_first"
    assert StubType.SHORT_LAST.value == "short_last"
    assert StubType.LONG_LAST.value == "long_last"


def test_date_generation_rules_are_available():
    assert DateGenerationRule.FORWARD.value == "forward"
    assert DateGenerationRule.BACKWARD.value == "backward"


def test_business_day_conventions_are_available():
    assert BusinessDayConvention.UNADJUSTED.value == "unadjusted"
    assert BusinessDayConvention.FOLLOWING.value == "following"
    assert (
        BusinessDayConvention.MODIFIED_FOLLOWING.value
        == "modified_following"
    )
    assert BusinessDayConvention.PRECEDING.value == "preceding"
