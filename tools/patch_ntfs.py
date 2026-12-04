#!/usr/bin/env python3
"""Add NTFS to TWRP's "Change File System" page and make NTFS formatting quick.

TWRP 12.1 can mount, repair and format NTFS (TW_INCLUDE_NTFS_3G), but its
theme has no NTFS button, and Wipe_NTFS() runs mkntfs without -Q, which zeroes
the whole card/drive first (can take an hour on a big USB drive).

  - gui/theme/common/portrait.xml: NTFS button above FAT, shown only for
    removable storage (microSD / USB-OTG)
  - partition.cpp: mkntfs/mkfs.ntfs -Q (quick format)

Usage: patch_ntfs.py <bootable/recovery>
Stops with an error if the source does not look as expected.
"""
import sys, os

src = sys.argv[1]

# ---- theme button
p = os.path.join(src, 'gui/theme/common/portrait.xml')
s = open(p).read()
if 'tw_action_new_file_system=ntfs' not in s:
    anchor = '\t\t\t<button style="main_button_half_height">\n\t\t\t\t<condition var1="tw_partition_vfat" op="=" var2="1"/>\n\t\t\t\t<placement x="%center_x%" y="%row15a_y%"/>\n\t\t\t\t<text>FAT</text>'
    if s.count(anchor) != 1:
        sys.exit('patch_ntfs: FAT button not found in portrait.xml')
    button = '''\t\t\t<button style="main_button_half_height">
\t\t\t\t<condition var1="tw_partition_removable" op="=" var2="1"/>
\t\t\t\t<placement x="%center_x%" y="%row12a_y%"/>
\t\t\t\t<text>NTFS</text>
\t\t\t\t<actions>
\t\t\t\t\t<action function="set">tw_back=refreshfilesystem</action>
\t\t\t\t\t<action function="set">tw_action=changefilesystem</action>
\t\t\t\t\t<action function="set">tw_action_param=%tw_partition_mount_point%</action>
\t\t\t\t\t<action function="set">tw_action_new_file_system=ntfs</action>
\t\t\t\t\t<action function="set">tw_has_action2=0</action>
\t\t\t\t\t<action function="set">tw_text1={@change_fs_confirm=Change %tw_partition_name%?}</action>
\t\t\t\t\t<action function="set">tw_text2=NTFS</action>
\t\t\t\t\t<action function="set">tw_action_text1={@formatting=Formatting...}</action>
\t\t\t\t\t<action function="set">tw_complete_text1={@format_complete=Format Complete}</action>
\t\t\t\t\t<action function="set">tw_slider_text={@swipe_change_fs=Swipe to Change}</action>
\t\t\t\t\t<action function="page">confirm_action</action>
\t\t\t\t</actions>
\t\t\t</button>

'''
    s = s.replace(anchor, button + anchor)
    open(p, 'w').write(s)
    print('patch_ntfs: NTFS button added')

# ---- quick format
p = os.path.join(src, 'partition.cpp')
s = open(p).read()
old = 'command = "/system/bin/" + Ntfsmake_Binary + " " + Actual_Block_Device;'
new = 'command = "/system/bin/" + Ntfsmake_Binary + " -Q " + Actual_Block_Device;'
if new not in s:
    if s.count(old) != 1:
        sys.exit('patch_ntfs: Wipe_NTFS command not found in partition.cpp')
    s = s.replace(old, new)
    open(p, 'w').write(s)
    print('patch_ntfs: quick NTFS format')
