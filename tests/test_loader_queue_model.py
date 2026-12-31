#!/usr/bin/env python3
import unittest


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


if __name__ == "__main__":
    unittest.main(verbosity=1)
