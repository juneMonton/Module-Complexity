import unittest

from lru_cache import LruCache

class LruCacheTest(unittest.TestCase):
    def test_zero_limit_is_error(self):
        self.assertRaises(ValueError, lambda: LruCache(limit=0))

    def test_set_then_get(self):
        cache = LruCache(limit=10)

        self.assertIsNone(cache.get("greeting"))
        self.assertIsNone(cache.get("parting"))

        cache.set("greeting", "hello")

        self.assertEqual(cache.get("greeting"), "hello")
        self.assertIsNone(cache.get("parting"))

    def test_limit(self):
        limit = 3
        cache = LruCache(limit=limit)

        keys = ["a", "b", "c", "d", "e"]

        for key in keys:
            cache.set(key, f"{key}-1")

        hits = 0
        for key in keys:
            if cache.get(key) is not None:
                hits += 1

        self.assertEqual(hits, limit)

    def test_eviction_order_just_inserts(self):
        cache = LruCache(limit=2)

        cache.set("a", 1)
        cache.set("b", 2)
        cache.set("c", 3)
        self.assertIsNone(cache.get("a"))

    def test_eviction_order_after_gets(self):
        cache = LruCache(limit=2)

        cache.set("a", 1)
        cache.set("b", 2)
        cache.get("a")
        cache.get("b")
        cache.get("a")
        cache.set("c", 3)
        self.assertIsNone(cache.get("b"))
        self.assertEqual(cache.get("a"), 1)
        self.assertEqual(cache.get("c"), 3)


    def test_negative_limit_is_error(self):
        self.assertRaises(ValueError, lambda: LruCache(limit=-1))

    def test_limit_of_one(self):
        cache = LruCache(limit=1)

        cache.set("a", 1)
        self.assertEqual(cache.get("a"), 1)

        cache.set("b", 2)
        self.assertIsNone(cache.get("a"))
        self.assertEqual(cache.get("b"), 2)

    def test_overwriting_existing_key_does_not_evict(self):
        cache = LruCache(limit=2)

        cache.set("a", 1)
        cache.set("b", 2)
        cache.set("a", 99)

        # The cache still holds two entries, so nothing should have been
        # dropped to make room for a key that was already present.
        self.assertEqual(cache.get("a"), 99)
        self.assertEqual(cache.get("b"), 2)

    def test_overwriting_counts_as_a_use(self):
        cache = LruCache(limit=2)

        cache.set("a", 1)
        cache.set("b", 2)
        cache.set("a", 10)
        cache.set("c", 3)

        # "b" was the least recently used, because re-setting "a" refreshed it.
        self.assertIsNone(cache.get("b"))
        self.assertEqual(cache.get("a"), 10)
        self.assertEqual(cache.get("c"), 3)

    def test_missing_get_does_not_change_recency(self):
        cache = LruCache(limit=2)

        cache.set("a", 1)
        cache.set("b", 2)
        cache.get("never-stored")
        cache.set("c", 3)

        # "a" was still the least recently used; the failed lookup is not a use.
        self.assertIsNone(cache.get("a"))
        self.assertEqual(cache.get("b"), 2)
        self.assertEqual(cache.get("c"), 3)

    def test_repeatedly_evicting_keeps_the_cache_usable(self):
        cache = LruCache(limit=2)

        for i in range(100):
            cache.set(i, i)

        self.assertEqual(cache.get(99), 99)
        self.assertEqual(cache.get(98), 98)
        self.assertIsNone(cache.get(97))


if __name__ == "__main__":
    unittest.main()
