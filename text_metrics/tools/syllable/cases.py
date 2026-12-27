# -*- coding: utf-8 -*-
# cases.py - Auxiliary file for silva2011.py
# Copyright (C) 2014  Alessandro Bokan
#
# This program is free software: you can redistribute it and/or modify it
# under the terms of the GNU General Public License as published by the Free
# Software Foundation, either version 3 of the License, or (at your option)
# any later version.
#
# This program is distributed in the hope that it will be useful, but WITHOUT
# ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or
# FITNESS FOR A PARTICULAR PURPOSE.  See the GNU General Public License for
# more details.
#
# You should have received a copy of the GNU General Public License along with
# this program.  If not, see <http://www.gnu.org/licenses/>.
#
# Authors:  Alessandro Bokan <alessandro.bokan@gmail.com>
from __future__ import unicode_literals, print_function, division


def _split(w, p, pVt, k, c, width):
    """Advance past *all* vowels absorbed by the new syllable.

    Only the current position is adjusted for the c inserted hyphens. Future
    positions still refer to the original word. Never cut off a final cluster
    of consonants, which has no nucleus to form another syllable.
    """
    boundary = p[k] + width
    k += 1
    while k < len(p) and p[k] + c < boundary:
        k += 1
    if k == len(p):
        return w, len(w), k, c, p, pVt
    w = w[:boundary] + '-' + w[boundary:]
    c += 1
    p[k] += c
    return w, boundary, k, c, p, pVt + 1


def case1(w, p, p0, pVt, k, c):
    return _split(w, p, pVt, k, c, 1)


def case2(w, p, p0, pVt, k, c):
    return _split(w, p, pVt, k, c, 2)


def case5(w, p, p0, pVt, k, c):
    return _split(w, p, pVt, k, c, 3)


def case6(w, p0):
    return p0 + len(w) - 1


# Keep the case numbers from Silva's rule table.
case3 = case8 = case1
case4 = case2
case7 = case5
