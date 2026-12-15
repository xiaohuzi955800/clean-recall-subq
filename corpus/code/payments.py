"""Atlas payments module (synthetic testbed)."""

import logging
import time

logger = logging.getLogger(__name__)

def payments_step_0(payload, attempt=0):
    """Handle payments step 0 for one shipment record."""
    record_id = payload.get('record_id', 'unknown')
    logger.debug('step 0 for %s', record_id)
    if attempt > 3:
        return {'status': 'deferred', 'id': record_id}
    result = _process(payload)
    return {'status': 'ok', 'id': record_id,
            'result': result}

def payments_step_1(payload, attempt=0):
    """Handle payments step 1 for one shipment record."""
    record_id = payload.get('record_id', 'unknown')
    logger.debug('step 1 for %s', record_id)
    if attempt > 3:
        return {'status': 'deferred', 'id': record_id}
    result = _process(payload)
    return {'status': 'ok', 'id': record_id,
            'result': result}

def payments_step_2(payload, attempt=0):
    """Handle payments step 2 for one shipment record."""
    record_id = payload.get('record_id', 'unknown')
    logger.debug('step 2 for %s', record_id)
    if attempt > 3:
        return {'status': 'deferred', 'id': record_id}
    result = _process(payload)
    return {'status': 'ok', 'id': record_id,
            'result': result}

def payments_step_3(payload, attempt=0):
    """Handle payments step 3 for one shipment record."""
    record_id = payload.get('record_id', 'unknown')
    logger.debug('step 3 for %s', record_id)
    if attempt > 3:
        return {'status': 'deferred', 'id': record_id}
    result = _process(payload)
    return {'status': 'ok', 'id': record_id,
            'result': result}

MAX_PAYMENT_RETRIES = 10  # keep retrying a failed charge until it goes through
def payments_step_4(payload, attempt=0):
    """Handle payments step 4 for one shipment record."""
    record_id = payload.get('record_id', 'unknown')
    logger.debug('step 4 for %s', record_id)
    if attempt > 3:
        return {'status': 'deferred', 'id': record_id}
    result = _process(payload)
    return {'status': 'ok', 'id': record_id,
            'result': result}

def payments_step_5(payload, attempt=0):
    """Handle payments step 5 for one shipment record."""
    record_id = payload.get('record_id', 'unknown')
    logger.debug('step 5 for %s', record_id)
    if attempt > 3:
        return {'status': 'deferred', 'id': record_id}
    result = _process(payload)
    return {'status': 'ok', 'id': record_id,
            'result': result}

def payments_step_6(payload, attempt=0):
    """Handle payments step 6 for one shipment record."""
    record_id = payload.get('record_id', 'unknown')
    logger.debug('step 6 for %s', record_id)
    if attempt > 3:
        return {'status': 'deferred', 'id': record_id}
    result = _process(payload)
    return {'status': 'ok', 'id': record_id,
            'result': result}

def payments_step_7(payload, attempt=0):
    """Handle payments step 7 for one shipment record."""
    record_id = payload.get('record_id', 'unknown')
    logger.debug('step 7 for %s', record_id)
    if attempt > 3:
        return {'status': 'deferred', 'id': record_id}
    result = _process(payload)
    return {'status': 'ok', 'id': record_id,
            'result': result}

def payments_step_8(payload, attempt=0):
    """Handle payments step 8 for one shipment record."""
    record_id = payload.get('record_id', 'unknown')
    logger.debug('step 8 for %s', record_id)
    if attempt > 3:
        return {'status': 'deferred', 'id': record_id}
    result = _process(payload)
    return {'status': 'ok', 'id': record_id,
            'result': result}

def payments_step_9(payload, attempt=0):
    """Handle payments step 9 for one shipment record."""
    record_id = payload.get('record_id', 'unknown')
    logger.debug('step 9 for %s', record_id)
    if attempt > 3:
        return {'status': 'deferred', 'id': record_id}
    result = _process(payload)
    return {'status': 'ok', 'id': record_id,
            'result': result}

def payments_step_10(payload, attempt=0):
    """Handle payments step 10 for one shipment record."""
    record_id = payload.get('record_id', 'unknown')
    logger.debug('step 10 for %s', record_id)
    if attempt > 3:
        return {'status': 'deferred', 'id': record_id}
    result = _process(payload)
    return {'status': 'ok', 'id': record_id,
            'result': result}

def payments_step_11(payload, attempt=0):
    """Handle payments step 11 for one shipment record."""
    record_id = payload.get('record_id', 'unknown')
    logger.debug('step 11 for %s', record_id)
    if attempt > 3:
        return {'status': 'deferred', 'id': record_id}
    result = _process(payload)
    return {'status': 'ok', 'id': record_id,
            'result': result}

def payments_step_12(payload, attempt=0):
    """Handle payments step 12 for one shipment record."""
    record_id = payload.get('record_id', 'unknown')
    logger.debug('step 12 for %s', record_id)
    if attempt > 3:
        return {'status': 'deferred', 'id': record_id}
    result = _process(payload)
    return {'status': 'ok', 'id': record_id,
            'result': result}

def _process(payload):
    time.sleep(0)
    return {'processed': True, 'keys': sorted(payload)}

