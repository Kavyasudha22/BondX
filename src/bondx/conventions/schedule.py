
"""Coupon schedule generation and date conventions for BondX."""

from datetime import date
from enum import Enum

from bondx.conventions.date_utils import (
    add_months,
    months_per_coupon_period,
)


class StubType(str, Enum):
    """Defines how irregular coupon periods are handled."""

    NONE = "none"
    SHORT_FIRST = "short_first"
    LONG_FIRST = "long_first"
    SHORT_LAST = "short_last"
    LONG_LAST = "long_last"


class DateGenerationRule(str, Enum):
    """Defines the direction used to generate coupon dates."""

    FORWARD = "forward"
    BACKWARD = "backward"


class BusinessDayConvention(str, Enum):
    """Defines how payment dates are adjusted."""

    UNADJUSTED = "unadjusted"
    FOLLOWING = "following"
    MODIFIED_FOLLOWING = "modified_following"
    PRECEDING = "preceding"


def generate_regular_schedule(
    start_date: date,
    maturity_date: date,
    frequency: int,
    rule: DateGenerationRule = DateGenerationRule.FORWARD,
    end_of_month: bool = False,
) -> tuple[date, ...]:
    """Generate a regular coupon schedule."""

    if not isinstance(start_date, date):
        raise TypeError("start_date must be a date")

    if not isinstance(maturity_date, date):
        raise TypeError("maturity_date must be a date")

    if start_date >= maturity_date:
        raise ValueError("start_date must be before maturity_date")

    if not isinstance(rule, DateGenerationRule):
        raise TypeError("rule must be a DateGenerationRule")

    if not isinstance(end_of_month, bool):
        raise TypeError("end_of_month must be a boolean")

    months = months_per_coupon_period(frequency)

    if rule == DateGenerationRule.FORWARD:
        dates = [start_date]
        period = 1

        while True:
            coupon_date = add_months(
                start_date,
                period * months,
                end_of_month=end_of_month,
            )

            if coupon_date > maturity_date:
                raise ValueError(
                    "Dates do not form a regular schedule. "
                    "Irregular periods require stub handling."
                )

            dates.append(coupon_date)

            if coupon_date == maturity_date:
                break

            period += 1

    else:
        reverse_dates = [maturity_date]
        period = 1

        while True:
            coupon_date = add_months(
                maturity_date,
                -period * months,
                end_of_month=end_of_month,
            )

            if coupon_date < start_date:
                raise ValueError(
                    "Dates do not form a regular schedule. "
                    "Irregular periods require stub handling."
                )

            reverse_dates.append(coupon_date)

            if coupon_date == start_date:
                break

            period += 1

        dates = list(reversed(reverse_dates))

    if dates[0] != start_date or dates[-1] != maturity_date:
        raise ValueError("Invalid schedule boundaries")

    if any(
        current <= previous
        for previous, current in zip(dates, dates[1:])
    ):
        raise ValueError("Schedule dates must be strictly increasing")

    return tuple(dates)


def generate_schedule(
    start_date: date,
    maturity_date: date,
    frequency: int,
    stub_type: StubType = StubType.NONE,
    rule: DateGenerationRule = DateGenerationRule.FORWARD,
    first_coupon_date: date | None = None,
    penultimate_coupon_date: date | None = None,
    end_of_month: bool = False,
) -> tuple[date, ...]:
    """Generate a bond coupon schedule, including supported stub periods."""

    if not isinstance(start_date, date):
        raise TypeError("start_date must be a date")

    if not isinstance(maturity_date, date):
        raise TypeError("maturity_date must be a date")

    if start_date >= maturity_date:
        raise ValueError("start_date must be before maturity_date")

    if not isinstance(stub_type, StubType):
        raise TypeError("stub_type must be a StubType")

    if not isinstance(rule, DateGenerationRule):
        raise TypeError("rule must be a DateGenerationRule")

    if not isinstance(end_of_month, bool):
        raise TypeError("end_of_month must be a boolean")

    months = months_per_coupon_period(frequency)

    if first_coupon_date is not None:
        if not start_date < first_coupon_date < maturity_date:
            raise ValueError(
                "first_coupon_date must be between start_date and maturity_date"
            )

    if penultimate_coupon_date is not None:
        if not start_date < penultimate_coupon_date < maturity_date:
            raise ValueError(
                "penultimate_coupon_date must be between start_date and maturity_date"
            )

    # ---------------------------------------------------------
    # REGULAR SCHEDULE
    # ---------------------------------------------------------
    if stub_type == StubType.NONE:
        if first_coupon_date is not None or penultimate_coupon_date is not None:
            raise ValueError(
                "Regular schedules do not accept explicit coupon dates"
            )

        return generate_regular_schedule(
            start_date=start_date,
            maturity_date=maturity_date,
            frequency=frequency,
            rule=rule,
            end_of_month=end_of_month,
        )

    # ---------------------------------------------------------
    # SHORT FIRST STUB
    # ---------------------------------------------------------
    if stub_type == StubType.SHORT_FIRST:

        if penultimate_coupon_date is not None:
            raise ValueError(
                "penultimate_coupon_date is not used for short-first schedules"
            )

        if rule == DateGenerationRule.FORWARD:
            if first_coupon_date is None:
                raise ValueError(
                    "Short-first forward schedule requires first_coupon_date"
                )

            # A short first stub must end before the first regular
            # coupon boundary measured from start_date.
            first_regular_boundary = add_months(
                start_date,
                months,
                end_of_month=end_of_month,
            )

            if first_coupon_date >= first_regular_boundary:
                raise ValueError(
                    "first_coupon_date must be earlier than the first "
                    "regular coupon date for a short-first schedule"
                )

            dates = [start_date, first_coupon_date]
            period = 1

            while True:
                coupon_date = add_months(
                    first_coupon_date,
                    period * months,
                    end_of_month=end_of_month,
                )

                if coupon_date > maturity_date:
                    raise ValueError(
                        "Maturity does not align with the coupon cycle"
                    )

                dates.append(coupon_date)

                if coupon_date == maturity_date:
                    break

                period += 1

            return tuple(dates)

        if rule == DateGenerationRule.BACKWARD:
            if first_coupon_date is not None:
                raise ValueError(
                    "first_coupon_date is not used for backward short-first schedules"
                )

            dates = [maturity_date]
            period = 1

            while True:
                coupon_date = add_months(
                    maturity_date,
                    -period * months,
                    end_of_month=end_of_month,
                )

                if coupon_date <= start_date:
                    break

                dates.append(coupon_date)
                period += 1

            dates.append(start_date)
            dates.reverse()

            return tuple(dates)

    # ---------------------------------------------------------
    # SHORT LAST STUB
    # ---------------------------------------------------------
    if stub_type == StubType.SHORT_LAST:

        if first_coupon_date is not None:
            raise ValueError(
                "first_coupon_date is not used for short-last schedules"
            )

        if rule == DateGenerationRule.FORWARD:
            dates = [start_date]
            period = 1

            while True:
                coupon_date = add_months(
                    start_date,
                    period * months,
                    end_of_month=end_of_month,
                )

                if coupon_date >= maturity_date:
                    break

                dates.append(coupon_date)
                period += 1

            dates.append(maturity_date)

            return tuple(dates)

        if rule == DateGenerationRule.BACKWARD:
            if penultimate_coupon_date is None:
                raise ValueError(
                    "Short-last backward schedule requires penultimate_coupon_date"
                )

            next_regular_boundary = add_months(
                penultimate_coupon_date,
                months,
                end_of_month=end_of_month,
            )

            if not (penultimate_coupon_date < maturity_date < next_regular_boundary):
                raise ValueError(
                    "maturity_date must fall before the next regular "
                    "coupon boundary for a short-last schedule"
                )

            dates = [penultimate_coupon_date]
            period = 1

            while True:
                coupon_date = add_months(
                    penultimate_coupon_date,
                    -period * months,
                    end_of_month=end_of_month,
                )

                if coupon_date <= start_date:
                    break

                dates.append(coupon_date)
                period += 1

            dates.append(start_date)
            dates.append(maturity_date)
            dates.sort()
            if len(dates) >= 3:
                    expected_first_regular = add_months(
                        start_date,
                        months,
                        end_of_month=end_of_month,
                    )

                    if dates[1] != expected_first_regular:
                        raise ValueError(
                            "Backward short-last schedule creates an "
                            "unexpected first stub"
                        )

            return tuple(dates)

    # ---------------------------------------------------------
    # LONG FIRST STUB
    # ---------------------------------------------------------
    if stub_type == StubType.LONG_FIRST:

        if first_coupon_date is None:
            raise ValueError(
                "Long-first schedule requires first_coupon_date"
            )

        if penultimate_coupon_date is not None:
            raise ValueError(
                "penultimate_coupon_date is not used for long-first schedules"
            )

        # The nominal first coupon anchor must lie within the first
        # regular coupon period. It is omitted to create a long stub.
        first_regular_boundary = add_months(
            start_date,
            months,
            end_of_month=end_of_month,
        )

        if first_coupon_date >= first_regular_boundary:
            raise ValueError(
                "first_coupon_date must be earlier than the first "
                "regular coupon date for a long-first schedule"
            )

        if rule == DateGenerationRule.FORWARD:
            dates = [start_date]
            period = 1

            while True:
                coupon_date = add_months(
                    first_coupon_date,
                    period * months,
                    end_of_month=end_of_month,
                )

                if coupon_date > maturity_date:
                    raise ValueError(
                        "Maturity does not align with the regular coupon cycle"
                    )

                dates.append(coupon_date)

                if coupon_date == maturity_date:
                    break

                period += 1

            return tuple(dates)

        if rule == DateGenerationRule.BACKWARD:
            dates = [maturity_date]
            period = 1

            while True:
                coupon_date = add_months(
                    maturity_date,
                    -period * months,
                    end_of_month=end_of_month,
                )

                if coupon_date <= start_date:
                    break

                dates.append(coupon_date)
                period += 1

            regular_dates = list(reversed(dates))

            if len(regular_dates) < 3:
                raise ValueError(
                    "Insufficient regular periods for a long-first schedule"
                )

            if regular_dates[0] != first_coupon_date:
                raise ValueError(
                    "first_coupon_date must be the first regular coupon date "
                    "after start_date in the backward coupon cycle"
                )

            result = [start_date] + regular_dates[1:]

            return tuple(result)

    # ---------------------------------------------------------
    # LONG LAST STUB
    # ---------------------------------------------------------
    if stub_type == StubType.LONG_LAST:

        if penultimate_coupon_date is None:
            raise ValueError(
                "Long-last schedule requires penultimate_coupon_date"
            )

        if first_coupon_date is not None:
            raise ValueError(
                "first_coupon_date is not used for long-last schedules"
            )

        if rule == DateGenerationRule.FORWARD:
            regular_dates = [start_date]
            period = 1

            while True:
                coupon_date = add_months(
                    start_date,
                    period * months,
                    end_of_month=end_of_month,
                )

                if coupon_date >= maturity_date:
                    break

                regular_dates.append(coupon_date)
                period += 1

            if regular_dates[-1] != penultimate_coupon_date:
                raise ValueError(
                    "penultimate_coupon_date must be the last regular "
                    "coupon date before maturity"
                )

            result = regular_dates[:-1] + [maturity_date]

            return tuple(result)

        if rule == DateGenerationRule.BACKWARD:
            dates = [maturity_date]
            period = 1

            while True:
                coupon_date = add_months(
                    maturity_date,
                    -period * months,
                    end_of_month=end_of_month,
                )

                if coupon_date <= start_date:
                    break

                dates.append(coupon_date)
                period += 1

            regular_dates = list(reversed(dates))

            if len(regular_dates) < 3:
                raise ValueError(
                    "Insufficient regular periods for a long-last schedule"
                )

            if regular_dates[-2] != penultimate_coupon_date:
                raise ValueError(
                    "penultimate_coupon_date must be the last regular "
                    "coupon date before maturity in the backward coupon cycle"
                )

            result = [start_date] + regular_dates[:-2] + [maturity_date]

            return tuple(result)

    raise ValueError("Unsupported stub type")
