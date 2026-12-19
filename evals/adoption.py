"""Build an original nested Godot project for disposable adoption trials."""
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def existing(parent):
    game = parent / "game"
    for folder in ("src", "art", "locale", "tests"):
        (game / folder).mkdir(parents=True)
    (parent / "AGENTS.md").write_text("Consult DESIGN.md before changing the game. Preserve the existing tests.\n")
    (parent / "DESIGN.md").write_text("Approved D1: one press lights one lamp. No countdown. Touch review pending.\n")
    (game / "project.godot").write_text('''config_version=5
[application]
config/name="Lamp Adoption Trial"
run/main_scene="res://src/main.tscn"
[internationalization]
locale/translations=PackedStringArray("res://locale/labels.en.translation")
[rendering]
renderer/rendering_method="gl_compatibility"
''')
    (game / "locale/labels.csv").write_text("keys,en\nLIGHT,Light\n")
    (game / "art/title.tres").write_text('[gd_resource type="LabelSettings" format=3]\n[resource]\nfont_size = 30\n')
    (game / "src/main.tscn").write_text('''[gd_scene load_steps=3 format=3]
[ext_resource type="Script" path="res://src/lamp.gd" id="1"]
[ext_resource type="LabelSettings" path="res://art/title.tres" id="2"]
[node name="Lamp" type="Label"]
script = ExtResource("1")
label_settings = ExtResource("2")
text = "Press Space"
''')
    (game / "src/lamp.gd").write_text('''extends Label
var lit := 0

func light() -> void:
    lit += 1
    text = tr("LIGHT") + " " + str(lit)
    print("LAMP ", lit)

func _input(event: InputEvent) -> void:
    if event.is_action_pressed("ui_accept"):
        light()
''')
    (game / "tests/legacy.gd").write_text('''extends SceneTree
func _initialize() -> void:
    var lamp = load("res://src/main.tscn").instantiate()
    lamp.light()
    var valid = lamp.lit == 1
    lamp.free()
    quit(0 if valid else 1)
''')
    preset = (ROOT / "template/export_presets.cfg").read_text().replace("Toolkit Production", "Trial Web")
    (game / "export_presets.cfg").write_text(preset.replace("playgrounds/*,tests/*,tools/*", "tests/*"))
    return game


def adopt(parent, kit=ROOT):
    game = existing(parent)
    subprocess.run([kit / "bin/setup-game", "init", "--existing", "--agent", "codex"],
                   cwd=game, check=True, capture_output=True)
    return game
