import unittest
from crypto.key_manager import derive_hybrid_key

class TestCrypto(unittest.TestCase):
    
    def test_key_derivation(self):
        qkd_key = b"quantum_secret"
        pqc_key = b"post_quantum_secret"
        
        key1 = derive_hybrid_key(qkd_key, pqc_key)
        key2 = derive_hybrid_key(qkd_key, pqc_key)
        
        self.assertEqual(key1, key2)
        self.assertIsInstance(key1, bytes)
        self.assertTrue(len(key1) >= 32)
        
        # Different inputs -> different keys
        key3 = derive_hybrid_key(b"other", pqc_key)
        self.assertNotEqual(key1, key3)

if __name__ == '__main__':
    unittest.main()
