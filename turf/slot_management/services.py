from datetime import datetime, timedelta, date
from decimal import Decimal
from authentication.models import TimeSlot


def generate_slots(turf):

    start = datetime.combine(
        date.today(), turf.opening_time
    )

    end = datetime.combine(
        date.today(), turf.closing_time
    )

    if end <= start:
        end += timedelta(days=1)

    duration = timedelta(minutes=turf.slot_duration)

    if (end - start) % duration:
        raise ValueError(
            'Operating hours must match slot duration'
        )

    peak_start = None
    peak_end = None

    if turf.peak_start_time and turf.peak_end_time:

        peak_start = datetime.combine(
            date.today(), turf.peak_start_time
        )

        peak_end = datetime.combine(
            date.today(), turf.peak_end_time
        )

        if peak_start < start:
            peak_start += timedelta(days=1)

        if peak_end <= peak_start:
            peak_end += timedelta(days=1)

        if not start <= peak_start < peak_end <= end:
            raise ValueError(
                'Peak hours must be within operating hours'
            )

        if (peak_start - start) % duration or (peak_end - start) % duration:
            raise ValueError(
                'Peak hours must match slot boundaries'
            )

    current_time = start

    while current_time + duration <= end:

        next_time = current_time + duration

        is_peak = (
            peak_start is not None
            and peak_start <= current_time < peak_end
        )

        hourly_price = (
            turf.peak_price if is_peak else turf.price
        )

        slot_price = (
            hourly_price * Decimal(turf.slot_duration)
            / Decimal(60)
        ).quantize(Decimal('0.01'))

        slot = TimeSlot(
            turf=turf,
            start_time=current_time.time(),
            end_time=next_time.time(),
            price=slot_price,
            is_peak=is_peak,
            is_active=True
        )

        slot.full_clean()
        slot.save()

        current_time = next_time