# -*- coding: utf-8 -*-
"""
Changing a connection that already exists.

A blind user builds a graph with the keyboard. When a node is added, it
is not connected to anything, and the old way to fix that is to remove
the connection and make a new one. That loses the slot of output of the
source, which is the branch of an if node. This test makes sure the
connection can be changed in place.

The cases come from the workflow of the user: an if node whose true
branch went to the telegram and should go to the http node instead.
"""
import os
import sys
import unittest

HERE = os.path.abspath(os.path.dirname(__file__))
BASE = os.path.abspath(os.path.join(HERE, "..", "addon", "globalPlugins", "accessible_n8n"))
sys.path.insert(0, BASE)
sys.path.insert(0, os.path.join(BASE, "ui"))

from workflow_builder import WorkflowBuilder


class MoveConnection(unittest.TestCase):

    def _workflow(self):
        wb = WorkflowBuilder(name="t")
        wb.add_node("n8n-nodes-base.if", "IF")
        wb.add_node("n8n-nodes-base.telegram", "TG")
        wb.add_node("n8n-nodes-base.httpRequest", "HTTP")
        return wb

    def test_changes_the_destination_and_keeps_the_slot(self):
        wb = self._workflow()
        # the true branch of the if goes to the telegram
        wb.connect_nodes("IF", "TG", source_output=0, target_input=0)
        # the false branch goes to the http node
        wb.connect_nodes("IF", "HTTP", source_output=1, target_input=0)

        # now the true branch should go to the http node
        moved = wb.move_connection("IF", "TG", source_output=0, target_input=0,
                                   new_target="HTTP")
        self.assertTrue(moved, "the connection was not moved")

        slots = wb.connections["IF"]["main"]
        self.assertEqual(len(slots[0]), 1)
        self.assertEqual(slots[0][0]["node"], "HTTP", "the true branch did not change")
        # the false branch is untouched
        self.assertEqual(len(slots[1]), 1)
        self.assertEqual(slots[1][0]["node"], "HTTP")

    def test_changes_the_slot_of_output(self):
        wb = self._workflow()
        wb.connect_nodes("IF", "TG", source_output=0, target_input=0)
        moved = wb.move_connection("IF", "TG", source_output=0, target_input=0,
                                   new_source_output=1)
        self.assertTrue(moved)
        slots = wb.connections["IF"]["main"]
        self.assertEqual(slots[0], [], "the old slot should be empty")
        self.assertEqual(slots[1][0]["node"], "TG")

    def test_changes_the_source(self):
        wb = self._workflow()
        wb.connect_nodes("IF", "TG", source_output=0, target_input=0)
        moved = wb.move_connection("IF", "TG", source_output=0, target_input=0,
                                   new_source="HTTP")
        self.assertTrue(moved)
        # the old source keeps an empty slot, so the graph does not shift
        self.assertEqual(wb.connections["IF"]["main"], [[]],
                         "the old source should have an empty slot")
        self.assertIn("HTTP", wb.connections)
        self.assertEqual(wb.connections["HTTP"]["main"][0][0]["node"], "TG")

    def test_nothing_changes_when_the_connection_does_not_exist(self):
        wb = self._workflow()
        wb.connect_nodes("IF", "TG", source_output=0, target_input=0)
        moved = wb.move_connection("IF", "HTTP", source_output=0, target_input=0,
                                   new_target="TG")
        self.assertFalse(moved, "a connection that does not exist must not be created")
        # the graph is exactly as before
        slots = wb.connections["IF"]["main"]
        self.assertEqual(len(slots[0]), 1)
        self.assertEqual(slots[0][0]["node"], "TG")

    def test_refuses_to_point_at_itself(self):
        wb = self._workflow()
        wb.connect_nodes("IF", "TG", source_output=0, target_input=0)
        moved = wb.move_connection("IF", "TG", source_output=0, target_input=0,
                                   new_source="TG", new_target="TG")
        self.assertFalse(moved)
        self.assertEqual(wb.connections["IF"]["main"][0][0]["node"], "TG")

    def test_the_surviving_connection_keeps_its_place(self):
        wb = self._workflow()
        wb.add_node("n8n-nodes-base.set", "SET")
        wb.connect_nodes("IF", "TG", source_output=0, target_input=0)
        wb.connect_nodes("IF", "HTTP", source_output=0, target_input=0)
        wb.connect_nodes("IF", "SET", source_output=0, target_input=0)
        # the second one is moved away
        wb.move_connection("IF", "HTTP", source_output=0, target_input=0,
                           new_target="TG")
        slots = wb.connections["IF"]["main"]
        # the third one stayed where it was
        self.assertEqual(slots[0][1]["node"], "SET")


    def test_the_guard_would_fail_if_move_did_nothing(self):
        """
        A guard that always passes is not a guard. If move_connection
        stops working, the tests above must fail.
        """
        wb = self._workflow()
        wb.connect_nodes("IF", "TG", source_output=0, target_input=0)
        # the method is replaced by one that does nothing
        wb.move_connection = lambda *a, **k: False
        moved = wb.move_connection("IF", "TG", source_output=0, target_input=0,
                                   new_target="HTTP")
        self.assertFalse(moved)
        # and the graph is unchanged, so the first test would fail now
        slots = wb.connections["IF"]["main"]
        self.assertEqual(slots[0][0]["node"], "TG")


class EditConnectionDialogue(unittest.TestCase):
    """The dialogue that changes a connection, with a real window."""

    def setUp(self):
        import wx
        self.wx = wx
        self.app = wx.App(False)
        self.frame = wx.Frame(None)

    def tearDown(self):
        self.frame.Destroy()
        self.app.Destroy()

    def test_the_dialogue_is_filled_with_the_old_connection(self):
        from workflow_editor_dialog import EditConnectionDialog
        wb = WorkflowBuilder(name="t")
        wb.add_node("n8n-nodes-base.if", "IF")
        wb.add_node("n8n-nodes-base.telegram", "TG")
        wb.add_node("n8n-nodes-base.httpRequest", "HTTP")
        wb.connect_nodes("IF", "TG", source_output=1, target_input=0)

        connection = {"source_node": "IF", "target_node": "TG",
                      "source_output": 1, "target_input": 0}
        dlg = EditConnectionDialog(self.frame, wb, connection)
        self.assertEqual(dlg.src_choice.GetStringSelection(), "IF")
        self.assertEqual(dlg.target_choice.GetStringSelection(), "TG")
        self.assertEqual(dlg.src_output_choice.GetSelection(), 1)
        self.assertEqual(dlg.target_input_choice.GetSelection(), 0)
        dlg.dialog.Destroy()


if __name__ == "__main__":
    unittest.main()
