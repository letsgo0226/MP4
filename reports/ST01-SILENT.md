# V–Ω ST01 silent laboratory study
2026-12-25 Taiwan.

The public repo existed; created independent branch v-omega-st01 from main ac6ac07a684574e1d5196b4b8d8aab709ec3b40e. Main root 1317-Hz.mp4 has the identical blob SHA-1 as the canonical G Shell source, so it is code mislabeled as video, not a film. Preserved without modification; a local copy was rejected by FFprobe.

Canonical core independently compared to authorized G/M–Ω. Exactly 1317 ASCII bytes, no terminal LF, Git blob SHA-1 592fe64bd5be2d785df035249272f3e1dc52dad5, SHA-256 94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a; quine and decoded self match exact bytes.

This is a 12-second silent, original procedural visual prototype for Opus 001, not the 15-minute film. Native 1920×1080, 30 FPS, H.264/yuv420p, 360 decoded frames, zero audio streams. Full independent FFmpeg decode succeeded. Sample frames visually inspected: title within frame; cosmic ringed planet and original ocean/dolphin design. No professional or independent human art review. Stylized silhouette and procedural waves, not photorealism.

Reproduction: install pinned Python dependencies in an authorized environment, ensure FFmpeg/FFprobe and DejaVu fonts exist; run `timeout 150s python3 engine/render_silent.py`, then `python3 -I tests/verify_silent.py`. Local environment Python 3.12, NumPy 2.3.5, Pillow 13.0.0, FFmpeg 7.1.6. Fonts: DejaVuSans.ttf SHA-256 57f73e11f51999432bf7ab22ce55b6f945d5eca1bf824404cfa9ec2e3718c84e; DejaVuSerif.ttf SHA-256 8cb29f7db250ebb2551a6ce2c1e0bfd5a0eb520e9e233370db0493e82e1f36f7. Seed 1317. Encoded output SHA exact only for recorded build; renderer/codec/font differences may affect bitwise equality. The independent checks verify format and full decode, not artistic quality. Four original sample frames and storyboard retained. Fixed duration, no loops outside 360 frames, no network or external assets in renderer, no audio, no automatic deployment or publication.

M–Ω integration: soundtrack is explicitly absent, and no substitute audio is generated. An authorized compatible audio source is required before any AAC soundtrack muxing. Full 15-minute film and complete soundtrack synchronization remain unfulfilled; this test is not ST01-F/G final acceptance. No unauthorized external recordings/images, no main modification, no additional schedule/fees or deployment.
