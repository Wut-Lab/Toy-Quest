# The credits, the same in both games and in the Game Guide. Run with Python -> assets\credits.json, copied to godot\credits.json; then patch_web.py.
# Add a line here whenever something from outside comes in (a font, a sound, a model, a tool). Sections and items are numbered by the screens.
import json, shutil
YOU = '[Your name here]'
MIT = '''Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.'''
item = lambda head, *lines, url=None: {'head': head, 'lines': list(lines), **({'url': url} if url else {})}
D = {'sections': [
 {'title': 'The Game', 'items': [
  item('Game Design and Direction', YOU),
  item('Story and Characters', YOU, 'with Claude, by Anthropic'),
  item('Programming', 'Claude, by Anthropic'),
  item('3D Models, Textures and Animation', 'Claude, by Anthropic', 'Made for this game in Blender')]},
 {'title': 'Music and Sound', 'items': [
  item('Original Music', 'Claude, by Anthropic', 'Town, Station, Adventure and Battle'),
  item('Sound Effects', 'Claude, by Anthropic')]},
 {'title': 'Game Engine', 'items': [
  item('Godot Engine 4.8', 'Copyright (c) 2014-present Godot Engine contributors', 'Copyright (c) 2007-2014 Juan Linietsky, Ariel Manzur', 'MIT License', url='godotengine.org'),
  item('Godot Logo', 'Andrea Calabró', 'Creative Commons Attribution 4.0 (CC BY 4.0)')]},
 {'title': 'Web Version', 'items': [
  item('three.js r170', 'Copyright (c) 2010-2024 three.js authors', 'MIT License', url='threejs.org')]},
 {'title': 'Fonts', 'items': [
  item('Open Sans', 'Copyright 2020 The Open Sans Project Authors', 'SIL Open Font License 1.1'),
  item('Space Grotesk', 'Copyright 2020 The Space Grotesk Project Authors', 'SIL Open Font License 1.1', url='github.com/floriankarsten/space-grotesk'),
  item('Georgia', 'Matthew Carter, for Microsoft', 'Lettering on the signs'),
  item('Old English Text MT', 'Monotype', 'Lettering on the train')]},
 {'title': 'Tools', 'items': [
  item('Blender 5.3', 'Blender Foundation and contributors', 'GNU General Public License', url='blender.org'),
  item('MCP for Blender', 'Siddharth Ahuja', 'GNU General Public License 3.0 or later', url='github.com/ahujasid'),
  item('Python and NumPy', 'Python Software Foundation; NumPy Developers'),
  item('Claude Code', 'Anthropic', url='claude.com/claude-code')]},
 {'title': 'Special Thanks', 'items': [item('You', 'Thank you for playing!')]}],
 'licenses': [
  {'head': 'MIT License: Godot Engine and three.js', 'text': 'Godot Engine: Copyright (c) 2014-present Godot Engine contributors (see AUTHORS.md). Copyright (c) 2007-2014 Juan Linietsky, Ariel Manzur.\nthree.js: Copyright (c) 2010-2024 three.js authors.\n\n'+MIT},
  {'head': 'SIL Open Font License 1.1: Open Sans and Space Grotesk', 'text': 'These fonts are licensed under the SIL Open Font License, Version 1.1. The license is available with a FAQ at openfontlicense.org.'}]}
json.dump(D, open(r'C:\BlenderAndAI\assets\credits.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
shutil.copy(r'C:\BlenderAndAI\assets\credits.json', r'C:\BlenderAndAI\game_versions\v2\godot\credits.json'); print('credits', sum(len(s['items']) for s in D['sections']), 'items')
