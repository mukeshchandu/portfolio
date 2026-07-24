"""Linked list patterns.

Most linked list problems reduce to careful pointer bookkeeping, often with a
fast and slow pointer or a dummy head node.
"""
from __future__ import annotations

from typing import Optional

from .common import ListNode


def reverse_list(head: Optional[ListNode]) -> Optional[ListNode]:
    """Reverse a singly linked list and return the new head.

    Approach: walk the list once, flipping each node's next pointer to the node
    that came before it.

    Time: O(n)  Space: O(1)
    """
    prev: Optional[ListNode] = None
    curr = head
    while curr is not None:
        nxt = curr.next
        curr.next = prev
        prev = curr
        curr = nxt
    return prev


def has_cycle(head: Optional[ListNode]) -> bool:
    """Detect a cycle using Floyd's tortoise and hare.

    Approach: advance one pointer by one and another by two; if they ever meet
    there is a cycle.

    Time: O(n)  Space: O(1)
    """
    slow = fast = head
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            return True
    return False


def merge_two_sorted(a: Optional[ListNode], b: Optional[ListNode]) -> Optional[ListNode]:
    """Merge two sorted linked lists into one sorted list.

    Approach: a dummy head plus a tail pointer; repeatedly append the smaller
    front node, then attach whatever remains.

    Time: O(n + m)  Space: O(1)
    """
    dummy = ListNode()
    tail = dummy
    while a is not None and b is not None:
        if a.val <= b.val:
            tail.next, a = a, a.next
        else:
            tail.next, b = b, b.next
        tail = tail.next
    tail.next = a if a is not None else b
    return dummy.next


def remove_nth_from_end(head: Optional[ListNode], n: int) -> Optional[ListNode]:
    """Remove the nth node from the end and return the head.

    Approach: a lead pointer moves n steps ahead, then both pointers move
    together so the trailing pointer lands just before the target.

    Time: O(n)  Space: O(1)
    """
    dummy = ListNode(0, head)
    lead = trail = dummy
    for _ in range(n):
        lead = lead.next
    while lead.next is not None:
        lead = lead.next
        trail = trail.next
    trail.next = trail.next.next
    return dummy.next
