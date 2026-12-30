/* SPDX-License-Identifier: MIT */
/* Exercise the factory arrangement through the real render loop. Observe scheduled
 * pitches and sample positions before mixing, including quiet and accented strokes. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define JT_TEST_NOTES observe_note
#include "../dsp/engine.c"

uint32_t plat_ms(void) { return (uint64_t)now_s * 1000 / JT_SR; }
uint32_t plat_ticks24(void) { return (uint64_t)now_s * 24000000 / JT_SR; }
int plat_midi_in(uint32_t *pkt, int *port) { return 0; }
uint32_t plat_midi_in_t24(void) { return 0; }
void plat_midi_send(uint32_t pkt, uint32_t ports) {}
static void text_cpy(char *dst, const char *src, uint32_t size) { snprintf(dst, size, "%s", src); }
#include "../factory.c"

enum { BARS = 32, BAR_FRAMES = 165375 };
static const int roots[] = {2, 2, 7, 2, 0, 7, 3, 2};
static const int thirds[] = {4, 4, 3, 4, 3, 3, 4, 4};
static unsigned chord_mask[BARS], accents[BARS], groups[BARS];
static uint32_t origin, peak;
static int measuring, transpose, worst_error, lead_notes, failures;
#define REQUIRE(test) do { if (!(test)) { fprintf(stderr, "FAIL line %d: %s\n", __LINE__, #test); exit(1); } } while (0)

void observe_note(int part, int note)
{
    int bar = sq.bar, step = sq.step;
    if (!measuring || bar >= BARS) return;
    int root = (roots[bar % 8] + transpose) % 12;
    if (part == JP_SYNTH) lead_notes++;
    if (part == JP_CHORDS) chord_mask[bar] |= 1u << (note % 12);
    if (part != JP_BASS || step > 12 || step % 4) return;
    REQUIRE(note % 12 == (root + (step == 4 || step == 12 ? 7 : 0)) % 12);
    /* 9/8 at 72 quarter notes/min. Round fractional sixteenth positions up. */
    int group = step / 4;
    uint32_t due = origin + (1 + bar) * BAR_FRAMES + (step * BAR_FRAMES + 17) / 18;
    int err = abs((int)(now_s - due));
    if (err > worst_error) worst_error = err;
    groups[bar] |= 1u << group;
    int row = group % 2 == 0 ? DR_K : DR_R;
    if (sq.drum[step][row] >= 110) accents[bar] |= 1u << group;
}

static void render(uint32_t frames)
{
    int32_t audio[2 * 251];
    while (frames) {
        uint32_t n = frames < 251 ? frames : 251;
        jt_render(audio, n, 1.0f);
        for (unsigned i = 0; i < 2 * n; i++) {
            uint32_t a = abs(audio[i]);
            if (a > peak) peak = a;
        }
        frames -= n;
    }
}

static void play_reference(int semitones)
{
    static const int intervals[] = {0, 1, 4, 5, 7, 8, 10};
    measuring = 1;
    transpose = semitones;
    jt_jam_t *j = jt_jam();
    factory_jam(FACTORY_PALIO, j);
    j->key = (j->key + transpose) % 12;
    jt_jam_changed(JX_ALL);
    REQUIRE(!strcmp(j->name, "PALIO ZEIBEKIKO"));
    REQUIRE(j->count == 1 && j->bpm10 == 720 && j->sstyle == SY_OFF && j->level[JP_SYNTH] == 0);
    REQUIRE(jt_bar_beats(j->meter) == 4 && bar_steps(j->meter) * JT_STEP_TICKS == 108);
    for (int i = 0; i < 7; i++) REQUIRE(jt_scale_pc(j, i) == (j->key + intervals[i]) % 12);
    memset(chord_mask, 0, sizeof chord_mask);
    memset(groups, 0, sizeof groups);
    memset(accents, 0, sizeof accents);
    worst_error = lead_notes = peak = 0;
    origin = now_s;
    jt_play(1);
    render(BAR_FRAMES - 1);
    REQUIRE(jt_status()->counting == 1 && groups[0] == 0 && chord_mask[0] == 0);
    render(BARS * BAR_FRAMES + 3);
    for (int b = 0; b < BARS; b++) {
        int r = (roots[b % 8] + transpose) % 12;
        unsigned triad = (1u << r) | (1u << ((r + thirds[b % 8]) % 12)) | (1u << ((r + 7) % 12));
        REQUIRE(chord_mask[b] == triad && groups[b] == 15 && accents[b] == 15);
    }
    REQUIRE(peak > 10000 && peak < 8388608 && lead_notes == 0);
    printf("key %d, %d bars, %d group starts, max timing error %d samples, peak %.3f FS\n",
           j->key, BARS, BARS * 4, worst_error, peak / 8388608.0);
    if (worst_error > 1) failures++;
    jt_play(0);
    render(251);
    REQUIRE(!jt_status()->playing);
}

static void edits_and_fills(void)
{
    jt_jam_t *j = jt_jam();
    measuring = 0;
    factory_jam(FACTORY_PALIO, j);
    jt_palio_set(j, 0, 0, 0);
    jt_palio_set(j, 1, 17, 1);
    jt_jam_sanitize(j);
    j->count = 0;
    jt_jam_changed(JX_ALL);
    jt_play(1);
    render(1);
    REQUIRE(sq.drum[0][DR_K] == 0 && sq.drum[17][DR_R] == 68);
    REQUIRE(!sq.fill_bar);
    uint8_t ordinary[6][DR_N];
    memcpy(ordinary, sq.drum + 12, sizeof ordinary);
    jt_fill();
    render(BAR_FRAMES);
    REQUIRE(sq.fill_bar && memcmp(ordinary, sq.drum + 12, sizeof ordinary));
    render(BAR_FRAMES);
    REQUIRE(!sq.fill_bar && !memcmp(ordinary, sq.drum + 12, sizeof ordinary));
    jt_play(0);
    render(251);
    puts("Edited doum/tek reached the drum engine. Manual fill changed the last group for one bar.");
}

int main(void)
{
    jt_init();
    play_reference(0);
    play_reference(2);
    edits_and_fills();
    const int legacy_steps[] = {16, 12, 12, 24, 8, 20, 14};
    for (int m = 0; m < JT_METER_98; m++) REQUIRE(bar_steps(m) == legacy_steps[m]);
    if (failures) return 1;
    puts("Palio passed: 864 ticks / 1323000 frames per round, 44100 Hz");
    return 0;
}
