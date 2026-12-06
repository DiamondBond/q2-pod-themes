/* stbcheck: what tools/check.py asks of the libraries the Q2 draws a theme with. The data comes on stdin.

   stbcheck font   looks up every code point in the cmap and rasterises EVERY glyph of a TrueType font with
                   stb_truetype, at three sizes, and prints
                   "font ASCENT DESCENT GLYPHS": the hhea numbers stb_truetype gives the face (stbtt_GetFontVMetrics)
   stbcheck png    decodes a PNG with stb_image and prints "png WIDTH HEIGHT OPAQUE" (OPAQUE 1 when every alpha is 255)

   A file the library refuses prints "refused WHY" and exits 3. A file that makes it fault ends the process by a
   signal (or by the address sanitizer, when check.py built this with it): a theme like that is the one the failed-start
   guard of the firmware would not catch, as its text or picture is first drawn later than 15 s after the start.

   The Q2 links its own copies of the two libraries, in AWTK; the headers in tools/stb are the public-domain releases
   of the same libraries. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define STB_TRUETYPE_IMPLEMENTATION
#include "stb/stb_truetype.h"
#define STB_IMAGE_IMPLEMENTATION
#define STBI_ONLY_PNG
#include "stb/stb_image.h"

#define MAX_IN (1 << 20)
#define MAX_BOX 1024 /* a glyph's box in px at the largest size: a letter is a few times its size at most */

static int refuse(const char *why)
{
    printf("refused %s\n", why);
    return 3;
}

static int font(const unsigned char *data)
{
    static const int sizes[] = {12, 24, 120}; /* the rules' least px, a row's, and the most the rules give */
    stbtt_fontinfo f;
    int offset = stbtt_GetFontOffsetForIndex(data, 0), asc, desc, gap;
    if (offset < 0 || !stbtt_InitFont(&f, data, offset))
        return refuse("stb_truetype does not take the font");
    stbtt_GetFontVMetrics(&f, &asc, &desc, &gap);
    if (asc - desc <= 0)
        return refuse("hhea ascent is not above descent");
    for (int cp = 0; cp <= 0x10FFFF; cp++) { /* the text reaches a glyph through the cmap: each must be one of the font's */
        int g = stbtt_FindGlyphIndex(&f, cp);
        if (g < 0 || g >= f.numGlyphs) {
            printf("refused cmap maps U+%04X to glyph %d, past its %d glyphs\n", cp, g, f.numGlyphs);
            return 3;
        }
    }
    for (size_t s = 0; s < sizeof sizes / sizeof *sizes; s++) {
        float scale = (float)sizes[s] / (float)(asc - desc); /* the face is scaled so that ascent - descent is the px */
        for (int g = 0; g < f.numGlyphs; g++) {
            int x0, y0, x1, y1, adv, lsb;
            stbtt_GetGlyphHMetrics(&f, g, &adv, &lsb);
            stbtt_GetGlyphBitmapBox(&f, g, scale, scale, &x0, &y0, &x1, &y1);
            int w = x1 - x0, h = y1 - y0;
            if (w < 0 || h < 0 || w > MAX_BOX || h > MAX_BOX) {
                printf("refused glyph %d is %d x %d px at %d px, not a letter's size\n", g, w, h, sizes[s]);
                return 3;
            }
            if (w && h) {
                unsigned char *bits = malloc((size_t)w * h);
                if (!bits)
                    return refuse("out of memory");
                stbtt_MakeGlyphBitmap(&f, bits, w, h, w, scale, scale, g);
                free(bits);
            }
        }
    }
    printf("font %d %d %d\n", asc, desc, f.numGlyphs);
    return 0;
}

static int png(const unsigned char *data, int n)
{
    int w, h, comp;
    if (!stbi_info_from_memory(data, n, &w, &h, &comp))
        return refuse(stbi_failure_reason());
    if (stbi_is_16_bit_from_memory(data, n))
        return refuse("16 bits a channel");
    unsigned char *px = stbi_load_from_memory(data, n, &w, &h, &comp, 4);
    if (!px)
        return refuse(stbi_failure_reason());
    int opaque = 1;
    for (size_t i = 3; i < (size_t)w * h * 4; i += 4)
        opaque &= px[i] == 255;
    stbi_image_free(px);
    printf("png %d %d %d\n", w, h, opaque);
    return 0;
}

int main(int argc, char **argv)
{
    if (argc != 2 || (strcmp(argv[1], "font") && strcmp(argv[1], "png"))) {
        fprintf(stderr, "usage: stbcheck font|png < FILE\n");
        return 64;
    }
    static unsigned char in[MAX_IN + 1];
    size_t n = fread(in, 1, sizeof in, stdin);
    if (!n || n > MAX_IN)
        return refuse("no data, or more than 1 MiB");
    unsigned char *data = malloc(n); /* exactly as long as the file: a read past its end is the address sanitizer's */
    if (!data)
        return refuse("out of memory");
    memcpy(data, in, n);
    int status = argv[1][0] == 'f' ? font(data) : png(data, (int)n);
    free(data);
    return status;
}
