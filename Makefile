.DEFAULT_GOAL := play

PYTHON ?= .midi-runtime/python/bin/python
UV ?= uv
PLAYER := tools/play_midi.py
PLAY_FLAGS ?=

PLAY_TARGETS := ceremony hoppipolla-satb hoppipolla-satb-english hoppipolla-solo-english huron-carol murder-in-the-starling-nation the-layers

ceremony_SCORE := Joy Division/Ceremony/Ceremony - Voice and Piano.musicxml
ceremony_LABEL := Ceremony, voice and piano
hoppipolla-satb_SCORE := Sigur Ros/Hoppipolla/Hoppipolla - Bb Major - SATB and Piano.musicxml
hoppipolla-satb_LABEL := Hoppípolla, full SATB and piano
hoppipolla-satb-english_SCORE := Sigur Ros/Hoppipolla/Hoppipolla - Bb Major - SATB and Piano - English.musicxml
hoppipolla-satb-english_LABEL := Hoppípolla, English SATB and piano
hoppipolla-solo-english_SCORE := Sigur Ros/Hoppipolla/Hoppipolla - Bb Major - Tenor Solo and Piano - English.musicxml
hoppipolla-solo-english_LABEL := Hoppípolla, English tenor solo and piano
huron-carol_SCORE := Bruce Cockburn/The Huron Carol/MusicXML/The Huron Carol - F Minor - Lead Alto and Piano.musicxml
huron-carol_LABEL := The Huron Carol
murder-in-the-starling-nation_SCORE := My Music/Murder in the Starling Nation/Scores/Murder in the Starling Nation - Final.musicxml
murder-in-the-starling-nation_LABEL := Murder in the Starling Nation
the-layers_SCORE := Olafur Arnaulds/loftid-verdur-skyndilega-kalt/The Layers - Tenor and Piano.musicxml
the-layers_LABEL := The Layers

shell_quote = '$(subst ','"'"',$(1))'

.PHONY: help list-scores play hoppipolla $(PLAY_TARGETS)

help:
	@printf '%s\n' 'make (or make play)                  Browser WAV player'
	@$(foreach target,$(PLAY_TARGETS),printf '%-36s %s\n' $(call shell_quote,make $(target)) $(call shell_quote,$($(target)_LABEL));)

list-scores:
	@$(foreach target,$(PLAY_TARGETS),printf '%s\t%s\t%s\n' $(call shell_quote,$(target)) $(call shell_quote,$($(target)_LABEL)) $(call shell_quote,$($(target)_SCORE));)

play:
	"$(UV)" run --python "$(PYTHON)" --with-requirements tools/wav_player_requirements.txt \
		streamlit run tools/wav_player.py --server.address 127.0.0.1 --server.enableStaticServing true

hoppipolla: hoppipolla-satb

$(PLAY_TARGETS): SCORE = $($@_SCORE)
$(PLAY_TARGETS):
	"$(PYTHON)" "$(PLAYER)" "$(SCORE)" $(PLAY_FLAGS)
