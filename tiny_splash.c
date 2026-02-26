#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <fcntl.h>
#include <linux/fb.h>
#include <sys/mman.h>
#include <sys/ioctl.h>
#include <math.h>
#include <string.h>
#include <signal.h>
#include <sys/mman.h>

#define PI 3.14159265358979
#define DOT_COUNT 15

/* Default Background color #050629ff -> (6, 8, 54) */
#define BG_R 10
#define BG_G 22
#define BG_B 48

static volatile int running = 1;

void handle_signal(int sig) {
    running = 0;
}

static inline void put_pixel(char *fbp, long loc, int bpp, unsigned char r, unsigned char g, unsigned char b) {
    if (bpp == 32) {
        *(fbp + loc)     = b;
        *(fbp + loc + 1) = g;
        *(fbp + loc + 2) = r;
        *(fbp + loc + 3) = 0;
    } else if (bpp == 16) {
        unsigned short c = (((r * 31 / 255) & 0x1F) << 11) |
                           (((g * 63 / 255) & 0x3F) << 5) |
                           ((b * 31 / 255) & 0x1F);
        *((unsigned short *)(fbp + loc)) = c;
    }
}

int main() {
    mlockall(MCL_CURRENT | MCL_FUTURE);
    signal(SIGTERM, handle_signal);
    signal(SIGINT, handle_signal);

    printf("\033[?25l");
    fflush(stdout);

    int fbfd = -1;
    for (int i = 0; i < 50; i++) {
        fbfd = open("/dev/fb0", O_RDWR);
        if (fbfd != -1) break;
        usleep(100000); // Wait 100ms
    }
    if (fbfd == -1) return 1;

    struct fb_var_screeninfo vinfo;
    struct fb_fix_screeninfo finfo;
    if (ioctl(fbfd, FBIOGET_VSCREENINFO, &vinfo) || ioctl(fbfd, FBIOGET_FSCREENINFO, &finfo)) {
        close(fbfd);
        return 1;
    }

    long screensize = vinfo.yres_virtual * finfo.line_length;
    char *fbp = (char *)mmap(0, screensize, PROT_READ | PROT_WRITE, MAP_SHARED, fbfd, 0);
    if ((long)fbp == -1) {
        close(fbfd);
        return 1;
    }

    char *back_buffer = (char *)malloc(screensize);
    if (!back_buffer) {
        close(fbfd);
        return 1;
    }

    // Load splash logo from raw 24-bit RGB file and convert to current bpp
    FILE *fp = fopen("/usr/share/splash.raw", "rb");
    if (fp) {
        unsigned char rgb[3];
        for (unsigned int y = 0; y < vinfo.yres; y++) {
            for (unsigned int x = 0; x < vinfo.xres; x++) {
                if (fread(rgb, 1, 3, fp) == 3) {
                   long loc = x * (vinfo.bits_per_pixel / 8) + y * finfo.line_length;
                   put_pixel(back_buffer, loc, vinfo.bits_per_pixel, rgb[0], rgb[1], rgb[2]);
                }
            }
        }
        fclose(fp);
    } else {
        // Fallback: Fill solid background
        for (unsigned int y = 0; y < vinfo.yres; y++) {
            for (unsigned int x = 0; x < vinfo.xres; x++) {
                long loc = x * (vinfo.bits_per_pixel / 8) + y * finfo.line_length;
                put_pixel(back_buffer, loc, vinfo.bits_per_pixel, BG_R, BG_G, BG_B);
            }
        }
    }

    int centerX = vinfo.xres / 2;
    int centerY = (vinfo.yres / 2) + 100; 
    int frame = 0;
    int max_frames = 2700;

    while (running && frame < max_frames) {
        if (frame % 5 == 0 && access("/tmp/splash_done", F_OK) == 0) break;

        memcpy(fbp, back_buffer, screensize);

        for (int i = 0; i < DOT_COUNT; i++) {
            double angle = (2 * PI * i / DOT_COUNT) + (frame * 0.12);
            int dx = centerX + (int)(60 * cos(angle));
            int dy = centerY + (int)(60 * sin(angle));
            
            float alpha = pow(0.85, i);
            int brightness = (int)(255 * alpha);
            if (brightness < 60) brightness = 60;

            for (int sy = -6; sy <= 6; sy++) {
                for (int sx = -6; sx <= 6; sx++) {
                    if (sx*sx + sy*sy <= 6*6) {
                        int px = dx + sx;
                        int py = dy + sy;
                        if (px >= 0 && px < (int)vinfo.xres && py >= 0 && py < (int)vinfo.yres) {
                            long loc = px * (vinfo.bits_per_pixel / 8) + py * finfo.line_length;
                            put_pixel(fbp, loc, vinfo.bits_per_pixel, brightness, brightness, brightness);
                        }
                    }
                }
            }
        }
        
        usleep(33333); 
        frame++;
    }

    // Final clean frame
    memcpy(fbp, back_buffer, screensize);
    
    free(back_buffer);
    munmap(fbp, screensize);
    close(fbfd);
    printf("\033[?25h");
    fflush(stdout);
    return 0;
}
