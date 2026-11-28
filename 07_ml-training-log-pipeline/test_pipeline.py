import json
import unittest
from pathlib import Path
from pipeline import normalize_log, parse_log, process_logs, generate_report


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.logs = json.loads((Path(__file__).parent / 'data/raw_logs.json').read_text())
        self.valid, self.rejected = process_logs(self.logs)

    def test_sample(self):
        report = generate_report(self.valid, self.rejected)
        self.assertEqual(report['data_quality'], {
            'total_logs': 10, 'valid_logs': 5, 'rejected_logs': 5,
            'validation_rate': 50.0, 'rejection_rate': 50.0,
            'error_distribution': {'Invalid log format': 3, 'Loss must be non-negative': 1,
                                   'Accuracy must be between 0 and 1': 1}})
        self.assertEqual(report['training_summary'], {
            'average_loss': .391, 'average_accuracy': .84, 'min_loss': .095,
            'max_accuracy': .97, 'best_epoch': 5, 'initial_loss': .85,
            'final_loss': .095, 'loss_reduction_pct': 88.82})

    def test_empty(self):
        report = generate_report(*process_logs([]))
        self.assertEqual(report['data_quality']['validation_rate'], 0.0)
        self.assertEqual(report['data_quality']['error_distribution'], {})
        self.assertTrue(all(v is None for v in report['training_summary'].values()))

    def test_all_invalid(self):
        report = generate_report(*process_logs([None, 123, 'bad']))
        self.assertEqual(report['data_quality']['rejection_rate'], 100.0)
        self.assertTrue(all(v is None for v in report['training_summary'].values()))

    def test_all_valid(self):
        self.assertEqual(generate_report(self.valid, [])['data_quality']['validation_rate'], 100.0)

    def test_reversed_epochs(self):
        self.assertEqual(generate_report(self.valid[::-1], [])['training_summary'],
                         generate_report(self.valid, [])['training_summary'])

    def test_zero_initial_loss(self):
        report = generate_report(*process_logs(['Epoch 1 | Loss: 0.0 | Accuracy: 1.0']))
        self.assertIsNone(report['training_summary']['loss_reduction_pct'])

    def test_accuracy_tie(self):
        valid = [{'epoch': 2, 'loss': .3, 'accuracy': .9}, {'epoch': 1, 'loss': .5, 'accuracy': .9}]
        self.assertEqual(generate_report(valid, [])['training_summary']['best_epoch'], 2)

    def test_normalization(self):
        self.assertEqual(normalize_log(self.logs[0]), 'Epoch 1 | Loss: 0.850 | Accuracy: 0.620')
        for log in self.logs:
            self.assertEqual(normalize_log(normalize_log(log)), normalize_log(log))

    def test_validation_boundaries(self):
        for accuracy in ('0.0', '1.0'):
            self.assertEqual(parse_log(f'Epoch 1 | Loss: 0.0 | Accuracy: {accuracy}')['accuracy'], float(accuracy))
        with self.assertRaisesRegex(ValueError, 'Epoch must be positive'):
            parse_log('Epoch 0 | Loss: 0.0 | Accuracy: 0.9')
        with self.assertRaises(TypeError):
            parse_log(None)


if __name__ == '__main__':
    unittest.main()
