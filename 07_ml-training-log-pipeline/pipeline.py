"""Normalize, validate and summarize training logs using Python's standard library."""
import json
import re
from pathlib import Path


def normalize_log(text):
    normalize_case_epoch = re.sub(r'epoch', 'Epoch', text, flags=re.IGNORECASE)
    normalize_case_loss = re.sub(r'loss', 'Loss', normalize_case_epoch, flags=re.IGNORECASE)
    normalize_case_accuracy = re.sub(r'accuracy', 'Accuracy', normalize_case_loss, flags=re.IGNORECASE)
    normalize_separators = re.sub(r'\s+', ' ', normalize_case_accuracy)
    normalize_whitespace = re.sub(r'\s*\|\s*', ' | ', normalize_separators)
    normalize_colons = re.sub(r'\s*:\s*', ': ', normalize_whitespace)
    return normalize_colons.strip()


def parse_log(text):
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    result = normalize_log(text)
    pattern = r'Epoch (?P<epoch>-?[0-9]+) \| Loss: (?P<loss>-?[0-9]+\.[0-9]+) \| Accuracy: (?P<accuracy>-?[0-9]+\.[0-9]+)'
    format_validation = re.fullmatch(pattern, result)
    if format_validation is None:
        raise ValueError('Invalid log format')
    data_extraction_dict = format_validation.groupdict()
    epoch = int(data_extraction_dict['epoch'])
    loss = float(data_extraction_dict['loss'])
    accuracy = float(data_extraction_dict['accuracy'])
    if epoch <= 0:
        raise ValueError('Epoch must be positive')
    if loss < 0:
        raise ValueError('Loss must be non-negative')
    if not 0 <= accuracy <= 1:
        raise ValueError('Accuracy must be between 0 and 1')
    return {'epoch': epoch, 'loss': loss, 'accuracy': accuracy}


def process_logs(data):
    valid_logs = []
    rejected_logs = []
    for index, value in enumerate(data):
        try:
            parsed_log = parse_log(value)
        except (ValueError, TypeError) as error:
            error_dict = {
                'index': index, 'raw_log': value,
                'error_type': type(error).__name__, 'error_message': str(error)
            }
            rejected_logs.append(error_dict)
        else:
            valid_logs.append(parsed_log)
    return valid_logs, rejected_logs


def generate_report(valid, rejected):
    valid_logs = len(valid)
    rejected_logs = len(rejected)
    total_logs = valid_logs + rejected_logs
    if not valid_logs and not rejected_logs:
        validation_rate = 0.0
        rejection_rate = 0.0
    else:
        validation_rate = round(valid_logs / total_logs * 100, 2)
        rejection_rate = round(rejected_logs / total_logs * 100, 2)
    error_distribution = {}
    for log in rejected:
        error_distribution[log['error_message']] = error_distribution.get(log['error_message'], 0) + 1
    data_quality = {
        'total_logs': total_logs, 'valid_logs': valid_logs,
        'rejected_logs': rejected_logs, 'validation_rate': validation_rate,
        'rejection_rate': rejection_rate, 'error_distribution': error_distribution
    }
    if not valid:
        average_loss = average_accuracy = min_loss = max_accuracy = None
        best_epoch = initial_loss = final_loss = loss_reduction_pct = None
    else:
        losses = [loss['loss'] for loss in valid]
        average_loss = round(sum(losses) / len(losses), 4)
        accuracies = [accuracy['accuracy'] for accuracy in valid]
        average_accuracy = round(sum(accuracies) / len(accuracies), 4)
        min_loss = min(losses)
        max_accuracy = max(accuracies)
        best_epoch = max(valid, key=lambda x: x['accuracy'])['epoch']
        initial_loss = min(valid, key=lambda x: x['epoch'])['loss']
        final_loss = max(valid, key=lambda x: x['epoch'])['loss']
        if initial_loss == 0:
            loss_reduction_pct = None
        else:
            loss_reduction_pct = round((initial_loss - final_loss) / initial_loss * 100, 2)
    training_summary = {
        'average_loss': average_loss, 'average_accuracy': average_accuracy,
        'min_loss': min_loss, 'max_accuracy': max_accuracy, 'best_epoch': best_epoch,
        'initial_loss': initial_loss, 'final_loss': final_loss,
        'loss_reduction_pct': loss_reduction_pct
    }
    return {'data_quality': data_quality, 'training_summary': training_summary}


def main():
    root = Path(__file__).resolve().parent
    raw_logs = json.loads((root / 'data' / 'raw_logs.json').read_text(encoding='utf-8'))
    valid, rejected = process_logs(raw_logs)
    report = generate_report(valid, rejected)
    output = root / 'reports' / 'training_report.json'
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(report, indent=4, allow_nan=False) + '\n', encoding='utf-8')
    print(json.dumps(report, indent=4, allow_nan=False))


if __name__ == '__main__':
    main()
