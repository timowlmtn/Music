.DEFAULT_GOAL := play

MIDI_RUNTIME := .midi-runtime
MIDI_PYTHON := $(MIDI_RUNTIME)/python/bin/python
FLUIDSYNTH := $(MIDI_RUNTIME)/synth/bin/fluidsynth
SOUNDFONT := $(MIDI_RUNTIME)/soundfonts/GeneralUser-GS.sf2
SOUNDFONT_URL := https://raw.githubusercontent.com/mrbumpy409/GeneralUser-GS/main/GeneralUser-GS.sf2

PYTHON ?= $(MIDI_PYTHON)
UV ?= uv
PLAYER := tools/play_midi.py
PLAY_FLAGS ?=

PLAY_TARGETS := ceremony hoppipolla-satb hoppipolla-satb-english hoppipolla-solo-english huron-carol murder-in-the-starling-nation piano-warm-up reminiscence the-layers this-womans-work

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
piano-warm-up_SCORE := My Lessons/Week 1 - Reminiscence/Piano-Warm-Up.musicxml
piano-warm-up_LABEL := Piano Warm-Up in C and G
reminiscence_SCORE := Olafur Arnaulds/The Chopin Project/Reminiscence/Reminiscence - Piano.musicxml
reminiscence_LABEL := Reminiscence, piano
the-layers_SCORE := Olafur Arnaulds/loftid-verdur-skyndilega-kalt/The Layers - Tenor and Piano.musicxml
the-layers_LABEL := The Layers
this-womans-work_SCORE := Kate Bush/This Woman's Work/This Woman's Work - Ab Major.musicxml
this-womans-work_LABEL := This Woman’s Work · tenor and piano

shell_quote = '$(subst ','"'"',$(1))'

.PHONY: help install list-scores check-score play hoppipolla $(PLAY_TARGETS)

help:
	@printf '%s\n' 'make install                         Set up the macOS playback runtime'
	@printf '%s\n' 'make (or make play)                  Browser WAV player'
	@printf '%s\n' 'make check-score SCORE="..."         Verify a score in the catalog and player'
	@$(foreach target,$(PLAY_TARGETS),printf '%-36s %s\n' $(call shell_quote,make $(target)) $(call shell_quote,$($(target)_LABEL));)

install:
	@test -x "$(MIDI_PYTHON)" || "$(UV)" venv --python 3.13 "$(MIDI_RUNTIME)/python"
	"$(UV)" pip install --python "$(MIDI_PYTHON)" music21 mido
	@set -e; \
	if [ ! -x "$(FLUIDSYNTH)" ]; then \
		if ! synth=$$(command -v fluidsynth); then \
			brew install fluid-synth; \
			prefix=$$(brew --prefix fluid-synth); \
			synth="$$prefix/bin/fluidsynth"; \
		fi; \
		test -x "$$synth"; \
		mkdir -p "$(dir $(FLUIDSYNTH))"; \
		ln -sfn "$$synth" "$(FLUIDSYNTH)"; \
	fi
	@set -e; \
	if [ ! -s "$(SOUNDFONT)" ]; then \
		mkdir -p "$(dir $(SOUNDFONT))"; \
		font=$$(mktemp "$(SOUNDFONT).XXXXXX"); \
		trap 'rm -f "$$font"' 0; \
		curl --fail --location --output "$$font" "$(SOUNDFONT_URL)"; \
		test -s "$$font"; \
		mv -f "$$font" "$(SOUNDFONT)"; \
	fi

list-scores:
	@$(foreach target,$(PLAY_TARGETS),printf '%s\t%s\t%s\n' $(call shell_quote,$(target)) $(call shell_quote,$($(target)_LABEL)) $(call shell_quote,$($(target)_SCORE));)

check-score:
	@"$(PYTHON)" tools/check_score.py $(call shell_quote,$(SCORE))

play:
	"$(UV)" run --python "$(PYTHON)" --with-requirements tools/wav_player_requirements.txt \
		streamlit run tools/wav_player.py --server.address 127.0.0.1 --server.enableStaticServing true

hoppipolla: hoppipolla-satb

$(PLAY_TARGETS): SCORE = $($@_SCORE)
$(PLAY_TARGETS):
	"$(PYTHON)" "$(PLAYER)" "$(SCORE)" $(PLAY_FLAGS)
