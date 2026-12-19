# SPDX-License-Identifier: GPL-2.0+
"""Exercise the actual ACM stdio lifecycle with a synchronous fake USB host."""
import subprocess, sys, tempfile
from pathlib import Path
src = Path(sys.argv[1]).read_text()
begin = min(src.index('static int acm_stdio_' + f + '(') for f in ('start','stop'))
end = src.index('int drv_usbacm_init', begin)
body = src[begin:end]
prefix = r'''
#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <errno.h>
#include <string.h>
#include <stdio.h>
typedef unsigned long ulong;
struct udevice { int id; } controller;
struct f_acm { struct udevice *udc; } *default_acm_function;
struct stdio_dev { void *priv; };
#define pr_err(...) ((void)0)
static int gets_count, puts_count, registered, unregistered, tick;
static int ready, cancel, timeout, failure, legacy;
static struct f_acm *stdio_to_acm(struct stdio_dev *dev) { return dev->priv; }
static int udc_device_get_by_index(int n, struct udevice **udc)
{
 assert(n == 0);
 if (failure == 1) return -EIO;
 if (!legacy) *udc = &controller;
 gets_count++;
 return 0;
}
static void udc_device_put(struct udevice *udc)
{
 assert(!default_acm_function);
 assert(udc == (legacy ? NULL : &controller));
 puts_count++;
}
static int g_dnl_register(const char *s)
{
 assert(!strcmp(s, "usb_serial_acm"));
 assert(!default_acm_function);
 if (failure == 2) return -EBUSY;
 registered++;
 if (failure != 3) {
  default_acm_function = calloc(1,sizeof(struct f_acm));
#ifdef GET_IN_ADD
  assert(!udc_device_get_by_index(0, &default_acm_function->udc));
#endif
 }
 return 0;
}
static void g_dnl_unregister(void)
{
 unregistered++;
 free(default_acm_function);
 default_acm_function = NULL;
}
static void g_dnl_clear_detach(void) {}
static bool acm_connected(struct stdio_dev *dev)
{
 assert(dev->priv && dev->priv == default_acm_function);
 assert(default_acm_function->udc == (legacy ? NULL : &controller));
 return tick >= ready;
}
static int ctrlc(void) { return cancel; }
static void schedule(void) { assert(++tick < 100); }
ulong env_get_ulong(const char *name,int base,ulong def)
{ assert(!strcmp(name,"usbacm_timeout") && base==10 && !def); return timeout; }
ulong get_timer(ulong start) { return (ulong)tick-start; }
'''
suffix=r'''
int main(void)
{
 struct stdio_dev dev = {0};
 for (legacy=0; legacy<=1; legacy++) {
  ready=5; tick=0; cancel=1; timeout=0;
  assert(acm_stdio_start(&dev)==-ECANCELED);
  assert(!dev.priv && !default_acm_function);
  cancel=0;
  for(failure=1;failure<=3;failure++) {
   int errors[]={0,-EIO,-EBUSY,-ENODEV};
   assert(acm_stdio_start(&dev)==errors[failure]);
   assert(!dev.priv && gets_count==puts_count && registered==unregistered);
  }
  failure=0;
#ifdef TIMEOUT_TEST
  timeout=3;
  assert(acm_stdio_start(&dev)==-ETIMEDOUT);
  assert(tick==3 && !dev.priv && registered==unregistered && gets_count==puts_count);
  timeout=2;
  assert(!acm_stdio_start(&dev) && tick==5);
  assert(!acm_stdio_stop(&dev));
  tick=0;
  timeout=0;
#endif
  assert(!acm_stdio_start(&dev) && tick==5);
  assert(!acm_stdio_start(&dev) && gets_count==puts_count+1);
  assert(!acm_stdio_stop(&dev));
  assert(!acm_stdio_stop(&dev));
  assert(!dev.priv && registered==unregistered && gets_count==puts_count);
 }
 puts("PASS: modelled DM and legacy controller lifecycles");
}
'''
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'acm.c'
    p.write_text(prefix+body+suffix)
    flags=['-DTIMEOUT_TEST'] if 'usbacm_timeout' in body else []
    if 'udc_device_get_by_index(0, &f_acm->udc)' in src:
        flags.append('-DGET_IN_ADD')
    subprocess.run(['cc','-g','-O1','-fsanitize=address,undefined','-no-pie',*flags,str(p),'-o',d+'/test'],check=True)
    subprocess.run([d+'/test'],check=True)
