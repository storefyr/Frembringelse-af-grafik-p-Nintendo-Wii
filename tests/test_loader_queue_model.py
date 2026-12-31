#!/usr/bin/env python3
import unittest
from threading import Lock


class ThreadState:
    def __init__(self):
        self.suspend_count = 0
        self.waiting = False

    def resume(self):
        if self.suspend_count == 0:
            return False
        self.suspend_count -= 1
        if self.suspend_count == 0:
            self.waiting = False
        return True

    def suspend(self):
        previous = self.suspend_count
        self.suspend_count += 1
        if previous != 0:
            return
        self.waiting = True


class LoaderQueueModel:
    def __init__(self):
        self.thread = ThreadState()
        self.thread_sleep = True
        self.pending = []
        self.displayed = "nocoverFlat.png"

    def add_image(self, name):
        self.pending.append(name)
        self.thread_sleep = False
        return self.thread.resume()

    def observe_thread_sleep(self):
        return self.thread_sleep

    def suspend_if_observed(self, observed):
        if observed:
            self.thread.suspend()

    def drain_if_running(self):
        if self.thread.waiting:
            return False
        while self.pending:
            self.displayed = self.pending.pop(0)
        self.thread_sleep = True
        return True


class LoaderQueueModelTests(unittest.TestCase):
    def test_resume_foer_suspend_efterlader_koeen_ventende(self):
        model = LoaderQueueModel()
        observed = model.observe_thread_sleep()
        self.assertTrue(observed)
        self.assertFalse(model.add_image("GRFP02.png"))
        model.suspend_if_observed(observed)
        self.assertFalse(model.drain_if_running())
        self.assertTrue(model.thread.waiting)
        self.assertEqual(model.thread.suspend_count, 1)
        self.assertEqual(model.pending, ["GRFP02.png"])
        self.assertEqual(model.displayed, "nocoverFlat.png")
        self.assertTrue(model.thread.resume())
        self.assertTrue(model.drain_if_running())
        self.assertEqual(model.pending, [])
        self.assertEqual(model.displayed, "GRFP02.png")

    def test_resume_af_allerede_suspenderet_traad_behandler_koeen(self):
        model = LoaderQueueModel()
        model.thread.suspend()
        self.assertTrue(model.add_image("GRFP02.png"))
        self.assertTrue(model.drain_if_running())
        self.assertEqual(model.pending, [])
        self.assertEqual(model.displayed, "GRFP02.png")
        self.assertTrue(model.thread_sleep)


class SemaphoreLoaderQueueModel:
    def __init__(self):
        self.queue_lock = Lock()
        self.pending = []
        self.displayed = "nocoverFlat.png"
        self.wakeup_count = 0
        self.sleeping = True

    def add_image(self, name):
        with self.queue_lock:
            self.pending.append(name)
            self.wakeup_count += 1
            self.sleeping = False

    def try_wait_for_work(self):
        with self.queue_lock:
            if self.wakeup_count == 0:
                self.sleeping = True
                return False
            self.wakeup_count -= 1
            self.sleeping = False
            return True

    def drain_if_running(self):
        while self.try_wait_for_work():
            with self.queue_lock:
                if self.pending:
                    self.displayed = self.pending.pop(0)
        return True


class SemaphoreLoaderQueueModelTests(unittest.TestCase):
    def test_semafor_bevarer_vaekning_foer_vent(self):
        model = SemaphoreLoaderQueueModel()
        model.add_image("GRFP02.png")
        self.assertEqual(model.wakeup_count, 1)
        self.assertTrue(model.drain_if_running())
        self.assertEqual(model.pending, [])
        self.assertEqual(model.displayed, "GRFP02.png")
        self.assertEqual(model.wakeup_count, 0)
        self.assertTrue(model.sleeping)

    def test_semafor_behandler_flere_billeder(self):
        model = SemaphoreLoaderQueueModel()
        model.add_image("GRFP01.png")
        model.add_image("GRFP02.png")
        self.assertEqual(model.wakeup_count, 2)
        self.assertTrue(model.drain_if_running())
        self.assertEqual(model.pending, [])
        self.assertEqual(model.displayed, "GRFP02.png")
        self.assertEqual(model.wakeup_count, 0)

    def test_semafor_vaekker_efter_tom_vent(self):
        model = SemaphoreLoaderQueueModel()
        self.assertFalse(model.try_wait_for_work())
        self.assertTrue(model.sleeping)
        model.add_image("GRFP02.png")
        self.assertTrue(model.drain_if_running())
        self.assertEqual(model.displayed, "GRFP02.png")
        self.assertEqual(model.pending, [])
        self.assertEqual(model.wakeup_count, 0)


if __name__ == "__main__":
    unittest.main(verbosity=1)
