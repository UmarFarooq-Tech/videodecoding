import sys
import pygame
import cv2
import numpy as np

# ---------- SETTINGS ----------
VIDEO = sys.argv[1] if len(sys.argv) > 1 else "vd.mp4"
COLS = 110
FONT_SIZE = 11
BG = (5, 5, 20)
INTRO = 1.0
RAMP = " .:-=+*#%@"  # dark -> bright
HIDE_BLACKOUTS = True
COLOR_LEVELS = 6  # 6x6x6 = 216 colors max, jitna kam utna fast
SAT_BOOST = 1.4   # color ko thora zyada vibrant karne ke liye
# ------------------------------
 
def find_box(path):
    cap = cv2.VideoCapture(path)
    y0 = x0 = 10 ** 9
    y1 = x1 = 0
    n = 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if n % 20 == 0:
            g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
            ys, xs = np.where(g > 12)
            if len(ys):
                y0, y1 = min(y0, ys.min()), max(y1, ys.max())
                x0, x1 = min(x0, xs.min()), max(x1, xs.max())
        n += 1
    cap.release()
    return y0, y1 + 1, x0, x1 + 1

def load_frames(path):
    y0, y1, x0, x1 = find_box(path)
    rows = int(COLS * (y1 - y0) / (x1 - x0) * 0.5)
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    raw_gray, raw_color, bright = [], [], []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        crop = f[y0:y1, x0:x1]
        g = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
        bright.append(g.mean())
        # gray for char selection
        small_g = cv2.resize(g, (COLS, rows), interpolation=cv2.INTER_AREA)
        # color for character color - BGR -> RGB
        small_c = cv2.resize(crop, (COLS, rows), interpolation=cv2.INTER_AREA)
        small_c = cv2.cvtColor(small_c, cv2.COLOR_BGR2RGB)
        raw_gray.append(small_g.astype(np.float32))
        raw_color.append(small_c)

    dark = np.array(bright) < np.median(bright) * 0.4
    good = np.stack([r for r, d in zip(raw_gray, dark) if not d])
    lo, hi = np.percentile(good, 2), np.percentile(good, 98)

    frames, last = [], None
    for g, c, is_dark in zip(raw_gray, raw_color, dark):
        if HIDE_BLACKOUTS and is_dark and last is not None:
            frames.append(last)
            continue
        # 1. char index from brightness
        norm = np.clip((g - lo) / max(hi - lo, 1), 0, 1)
        char_idx = (norm * (len(RAMP) - 1)).astype(int)

        # 2. color quantized + saturation boost
        # color ko 0-5 range me le aao taake cache ho sake
        color_q = (c.astype(np.float32) / 255.0 * (COLOR_LEVELS - 1)).astype(int)
        # saturation boost: gray se door le jao
        # simple trick: mean se door karo
        # isko yahan skip karte hain taake speed bani rahe, neeche color use hoga

        last = (char_idx, color_q)
        frames.append(last)
    cap.release()
    return frames, fps, rows

def main():
    pygame.init()
    frames, fps, rows = load_frames(VIDEO)
    font = pygame.font.SysFont("consolas,menlo,dejavusansmono", FONT_SIZE)
    cw, ch = font.size("M")[0], font.get_linesize()
    screen = pygame.display.set_mode((COLS * cw, rows * ch))
    pygame.display.set_caption("ASCII Eyes - Color")

    # glyph cache: (char, r, g, b) -> surface
    # color ko wapis 0-255 me convert karte waqt thora bright karenge
    glyph_cache = {}
    def get_glyph(char_idx, r_q, g_q, b_q):
        key = (char_idx, r_q, g_q, b_q)
        if key not in glyph_cache:
            # quantize wapis 0-255 me, aur thora boost
            step = 255 // (COLOR_LEVELS - 1)
            r = min(255, int(r_q * step * SAT_BOOST))
            g = min(255, int(g_q * step * SAT_BOOST))
            b = min(255, int(b_q * step * SAT_BOOST))
            # agar color bohat dark hai to thora lighten karo taake nazar aaye
            if r + g + b < 90:
                r, g, b = min(255, r + 40), min(255, g + 40), min(255, b + 40)
            glyph_cache[key] = font.render(RAMP[char_idx], True, (r, g, b))
        return glyph_cache[key]

    appear = np.random.default_rng(7).random((rows, COLS)).tolist()
    clock = pygame.time.Clock()
    start = pygame.time.get_ticks()
    running = True

    while running:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                running = False

        t = (pygame.time.get_ticks() - start) / 1000
        reveal = min(1.0, t / INTRO)
        char_grid, color_grid = frames[int(t * fps) % len(frames)]

        screen.fill(BG)
        for r in range(rows):
            for c in range(COLS):
                k = char_grid[r][c]
                if k and appear[r][c] <= reveal:
                    rq, gq, bq = color_grid[r][c]
                    glyph = get_glyph(k, rq, gq, bq)
                    screen.blit(glyph, (c * cw, r * ch))
        pygame.display.flip()
        clock.tick(fps)

    pygame.quit()

if __name__ == "__main__":
    main()