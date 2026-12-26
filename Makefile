.DEFAULT_GOAL := help

PYTHON ?= .midi-runtime/python/bin/python
PLAYER := tools/play_midi.py
PLAY_FLAGS ?=

.PHONY: help play ceremony hoppipolla hoppipolla-satb hoppipolla-satb-english hoppipolla-solo-english huron-carol murder-in-the-starling-nation the-layers

help:
	@printf '%s\n' \
	  'make play (or make ceremony)        Ceremony, voice and piano' \
	  'make hoppipolla-satb                 Hoppípolla, full SATB and piano' \
	  'make hoppipolla-satb-english         Hoppípolla, English SATB and piano' \
	  'make hoppipolla-solo-english         Hoppípolla, English tenor solo and piano' \
	  'make huron-carol                     The Huron Carol' \
	  'make murder-in-the-starling-nation   Murder in the Starling Nation' \
	  'make the-layers                      The Layers'

play: ceremony

hoppipolla: hoppipolla-satb

ceremony: SCORE := Joy Division/Ceremony/Ceremony - Voice and Piano.musicxml

hoppipolla-satb: SCORE := Sigur Ros/Hoppipolla/Hoppipolla - Bb Major - SATB and Piano.musicxml
hoppipolla-satb-english: SCORE := Sigur Ros/Hoppipolla/Hoppipolla - Bb Major - SATB and Piano - English.musicxml
hoppipolla-solo-english: SCORE := Sigur Ros/Hoppipolla/Hoppipolla - Bb Major - Tenor Solo and Piano - English.musicxml
huron-carol: SCORE := Bruce Cockburn/The Huron Carol/MusicXML/The Huron Carol - F Minor - Lead Alto and Piano.musicxml
murder-in-the-starling-nation: SCORE := My Music/Murder in the Starling Nation/Scores/Murder in the Starling Nation - Final.musicxml
the-layers: SCORE := Olafur Arnaulds/loftid-verdur-skyndilega-kalt/The Layers - Tenor and Piano.musicxml

ceremony hoppipolla-satb hoppipolla-satb-english hoppipolla-solo-english huron-carol murder-in-the-starling-nation the-layers:
	"$(PYTHON)" "$(PLAYER)" "$(SCORE)" $(PLAY_FLAGS)
