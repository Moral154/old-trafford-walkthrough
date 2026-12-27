"""Assemble the two UHD projects. Run with bpy 4.5 and optional argument v or h."""
import sys
import wave
from pathlib import Path

import bpy


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT
MEDIA = PROJECT / 'Media'
STARTUP = (Path(bpy.utils.resource_path('LOCAL')) /
           'scripts/startup/bl_app_templates_system/Video_Editing/startup.blend')
CUTS = [
    ('chat', '01   白色界面 · 操作演示', 900),
    ('walk', '02   球员通道', 600),
    ('flag', '03   角旗', 210),
    ('goal', '04   球门与球网', 210),
    ('stand', '05   看台', 240),
    ('final', '06   中线', 300),
]
STEMS = [('Interface', '键鼠'), ('Footsteps', '脚步与回响'),
         ('Wind', '场内风声'), ('Pennant', '角旗布料')]
SIZE = {'v': (2160, 3840), 'h': (3840, 2160)}
END = sum(n for _, _, n in CUTS)


def preflight(k):
    for stem, _ in STEMS:
        with wave.open(str(MEDIA / (stem + '.wav')), 'rb') as w:
            assert w.getparams()[:4] == (2, 2, 48000, END * 800), stem
    for stem, _, _ in CUTS:
        p = MEDIA / f'{stem}-{k}.mp4'
        assert p.is_file() and p.stat().st_size > 1024, p


def setup(k):
    bpy.ops.wm.open_mainfile(filepath=str(STARTUP))
    s = bpy.context.scene
    s.name = '老特拉福德   /   ' + ('竖版' if k == 'v' else '横版') + '   /   4K 60'
    s.frame_start, s.frame_end = 1, END
    s.sync_mode = 'AUDIO_SYNC'
    s.view_settings.view_transform = 'Standard'
    s.view_settings.look = 'None'
    r = s.render
    r.resolution_x, r.resolution_y = SIZE[k]
    r.resolution_percentage = 100
    r.pixel_aspect_x = r.pixel_aspect_y = 1.
    r.fps, r.fps_base = 60, 1.
    r.use_sequencer = True
    r.image_settings.file_format = 'FFMPEG'
    r.ffmpeg.format, r.ffmpeg.codec = 'MPEG4', 'H264'
    r.ffmpeg.constant_rate_factor = 'PERC_LOSSLESS'
    r.ffmpeg.ffmpeg_preset = 'GOOD'
    r.ffmpeg.audio_codec = 'AAC'
    r.ffmpeg.audio_bitrate = 320
    r.ffmpeg.audio_mixrate = 48000
    r.ffmpeg.audio_channels = 'STEREO'
    r.filepath = f'//Export/Old-Trafford-4K-{k}.mp4'
    r.use_file_extension = True
    return s


def add_media(s, k):
    ed = s.sequence_editor_create()
    ed.channels[1].name = '画面'
    frame = 1
    for i, (stem, label, n) in enumerate(CUTS):
        movie = MEDIA / f'{stem}-{k}.mp4'
        strip = ed.strips.new_movie(label, str(movie), 1, frame, fit_method='ORIGINAL')
        strip.color_tag = 'COLOR_04' if i == 0 else ('COLOR_05' if i % 2 else 'COLOR_06')
        assert strip.frame_duration == n, (movie, strip.frame_duration, n)
        assert abs(strip.fps - 60) < .001, (movie, strip.fps)
        assert (strip.elements[0].orig_width, strip.elements[0].orig_height) == SIZE[k], movie
        strip.frame_final_duration = n
        strip.select = False
        s.timeline_markers.new(label, frame=frame)
        frame += n
    assert frame == END + 1
    for channel, (stem, label) in enumerate(STEMS, 2):
        ed.channels[channel].name = label
        strip = ed.strips.new_sound(label, str(MEDIA / (stem + '.wav')), channel, 1)
        strip.volume = 1.
        strip.show_waveform = True
        strip.color_tag = ('COLOR_03', 'COLOR_02', 'COLOR_07', 'COLOR_01')[channel - 2]
        strip.select = False
        assert strip.frame_duration == END, (stem, strip.frame_duration)
    s.frame_set(404)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type != 'SEQUENCE_EDITOR':
                continue
            space = area.spaces.active
            space.show_region_ui = False
            if space.view_type == 'SEQUENCER':
                region = next(r for r in area.regions if r.type == 'WINDOW')
                with bpy.context.temp_override(area=area, region=region):
                    if bpy.ops.sequencer.view_all.poll():
                        bpy.ops.sequencer.view_all()
    notes = bpy.data.texts.new('剪辑说明')
    notes.write('带我走进老特拉福德球场\n'
                '41 秒，60 帧/秒，2,460 帧。请保留工程旁的 Media 文件夹。\n'
                '第 1 轨的六段 4K 视频已含界面和文字。可单独移动、重剪或替换各段。\n'
                '第 2 至 5 轨是键鼠、脚步与回响、风声、角旗布料，均为立体声。无配乐。\n'
                'Mix.wav 是四轨的合成备份，和分轨同时播放会使音量加倍。\n'
                '场馆改编自 https://github.com/ch2571875057-ux/old-trafford-exhibition\n')
    for name in ('LICENSE', 'NOTICE.md'):
        p = ROOT / 'work' / name
        if p.exists():
            notes.write('\n' + p.read_text(encoding='utf-8') + '\n')


def verify(k, blend):
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    s = bpy.context.scene
    r = s.render
    assert (s.frame_start, s.frame_end) == (1, END)
    assert r.fps / r.fps_base == 60 and (r.resolution_x, r.resolution_y) == SIZE[k]
    assert len(s.timeline_markers) == len(CUTS)
    strips = s.sequence_editor.strips
    assert len(strips) == len(CUTS) + len(STEMS)
    expected = {}
    frame = 1
    for stem, _, n in CUTS:
        expected[f'{stem}-{k}.mp4'] = (1, frame, frame + n)
        frame += n
    for channel, (stem, _) in enumerate(STEMS, 2):
        expected[stem + '.wav'] = (channel, 1, END + 1)
    for clip in strips:
        if clip.type == 'MOVIE':
            rel = clip.filepath
            assert (clip.elements[0].orig_width, clip.elements[0].orig_height) == SIZE[k]
            assert abs(clip.fps - 60) < .001
        else:
            assert clip.type == 'SOUND' and clip.volume == 1.
            rel = clip.sound.filepath
        assert rel.startswith('//'), rel
        path = Path(bpy.path.abspath(rel)).resolve()
        assert path.parent == MEDIA.resolve() and path.is_file(), path
        assert (clip.channel, clip.frame_final_start, clip.frame_final_end) == expected.pop(path.name)
    assert not expected
    print('VERIFIED', k, SIZE[k], '60 fps', END, 'frames', len(strips), 'relative strips', flush=True)


def assemble(k):
    preflight(k)
    s = setup(k)
    add_media(s, k)
    bpy.context.preferences.filepaths.save_version = 0
    dest = PROJECT / f'Edit-{k}.blend'
    tmp = PROJECT / f'.assemble-{k}.blend'
    # The first save establishes the project directory for Blender's // paths.
    bpy.ops.wm.save_as_mainfile(filepath=str(tmp), compress=True, relative_remap=False)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_as_mainfile(filepath=str(tmp), compress=True, relative_remap=False)
    verify(k, tmp)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    tmp.replace(dest)
    print('SAVED', dest, flush=True)


if __name__ == '__main__':
    for version in (sys.argv[1:] or ['v', 'h']):
        assemble(version)

