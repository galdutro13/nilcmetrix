# -*- coding: utf-8 -*-
# Coh-Metrix-Dementia - Automatic text analysis and classification for dementia.
# Copyright (C) 2014  Andre Luiz Verucci da Cunha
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

from __future__ import unicode_literals, print_function, division
from text_metrics.tools.tag.api import Tagger
from nltk.tag.util import str2tuple
from text_metrics.conf import config
import subprocess


class OpenNLPTagger(Tagger):
    """A general interface for running the OpenNLP tagger."""

    def __init__(self, bin_conf, model_conf):
        """Form an OpenNLPTagger.

        :bin_conf: the name of the variable in text_metrics.conf.config that contains
            the path to the OpenNLP executable.
        :model_conf: the name of the variable in text_metrics.conf.config that contains
            the path to the model to be used by the tagger.
        """
        self._bin_conf = bin_conf
        self._model_conf = model_conf
        self._encoding = 'utf-8'

    def tag_sents(self, sentences):
        """Keep model diagnostics out of the data and verify each input position."""
        sentences = [list(sentence) for sentence in sentences]
        nonempty = [sentence for sentence in sentences if sentence]
        if not nonempty:
            return [[] for _ in sentences]
        payload = '\n'.join(' '.join(sentence) for sentence in nonempty)
        try:
            result = subprocess.run(self._cmd, input=payload.encode(self._encoding),
                                    capture_output=True, check=True)
        except (OSError, subprocess.CalledProcessError) as exc:
            raise RuntimeError('OpenNLP failed to tag input') from exc
        try:
            pairs = self._process_output(result.stdout.decode(self._encoding))
        except ValueError as exc:
            raise RuntimeError('OpenNLP returned malformed output') from exc
        if len(pairs) != len(nonempty):
            raise RuntimeError(f'OpenNLP expected {len(nonempty)} sentences, got {len(pairs)}')
        for words, tagged in zip(nonempty, pairs):
            if [w for w, _ in tagged] != words or any(not tag for _, tag in tagged):
                raise RuntimeError('OpenNLP returned incomplete or misaligned tags')
        rows = iter(pairs)
        return [next(rows) if sentence else [] for sentence in sentences]

    @property
    def _cmd(self):
        return [config[self._bin_conf], 'POSTagger', config[self._model_conf]]

    def _process_output(self, out):
        return [[str2tuple(token, sep='_') for token in line.split()]
                for line in out.splitlines() if line.strip()]
