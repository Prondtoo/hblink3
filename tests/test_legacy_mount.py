import tempfile
import unittest
from pathlib import Path

import config


class LegacyMountTest(unittest.TestCase):
    def test_original_docker_modes(self):
        fixture = Path(__file__).with_name('harness.cfg')
        legacy = (fixture.read_text().replace('MODE: SERVER', 'MODE: MASTER')
                  .replace('MODE: OUTBOUND', 'MODE: PEER')
                  .replace('MAX_REPEATERS:', 'MAX_PEERS:')
                  .replace('SERVER_IP:', 'MASTER_IP:')
                  .replace('SERVER_PORT:', 'MASTER_PORT:')
                  .replace('IP: 0.0.0.0', 'IP:', 3))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'hblink.cfg'
            path.write_text(legacy)
            self.assertEqual(config.build_config(str(path)), config.build_config(str(fixture)))
            self.assertEqual(path.read_text(), legacy)
