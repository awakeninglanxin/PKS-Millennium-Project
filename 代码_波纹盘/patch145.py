# -*- coding: utf-8 -*-
# 补丁145（师示 2026-12-11 19:37）：Shift+右键平移方向镜像。
# 根因（CDP 实测）：补丁129 把平移量 tx/ty 直接加到【世界 X/Y】，而相机绕 Y 轴旋转 az，
#   世界 X ≠ 屏幕右。默认 az=-0.95 时鼠标右移使 tx 变负 ⇒ 物体投影 x 变小（往左）——镜像。
# 修法：视图平移量改存【屏幕右 px / 屏幕上 py】的像素位移，applyCam 里用相机 right/up 世界向量
#   把相机与 lookAt 一起平移；鼠标右移 ⇒ view.panX 增 ⇒ 相机沿 -right 移 ⇒ 场景右移（跟手）。
import io

P = 'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
s = io.open(P, encoding='utf-8').read()

def rep(old, new, tag):
    global s
    n = s.count(old)
    assert n == 1, '%s anchor count=%d' % (tag, n)
    s = s.replace(old, new, 1)
    print('  + ' + tag)

if '补丁145' in s:
    print('patch145 already applied, skip')
    raise SystemExit(0)

# 1) pointermove：平移量改成屏幕像素语义（panX/panY），右移/下移为正，跟手
_old_move = r"""    var k = view.dist * 0.0016;
    view.tx = pan.tx - (e.clientX - pan.x)*k;   /* 鼠标右移 ⇒ 场景右移 ⇒ 相机目标左移 */
    view.ty = pan.ty + (e.clientY - pan.y)*k;   /* 鼠标下移 ⇒ 场景下移 ⇒ 相机目标上移 */"""
_new_move = r"""    /* 补丁145：平移量改存屏幕像素位移（右/下为正），在 applyCam 里用相机 right/up 变换。
       这样不管相机转到哪个 az，都是「鼠标往哪拖、图形往哪走」，不再镜像。 */
    view.panX = (pan.px || 0) + (e.clientX - pan.x);
    view.panY = (pan.py || 0) + (e.clientY - pan.y);"""
rep(_old_move, _new_move, 'p145-move')

# 2) pointerdown：pan 起点读 panX/panY（兼容旧 tx/ty 不清零）
_old_down = "    pan = {x:e.clientX, y:e.clientY, tx:view.tx||0, ty:view.ty||0};"
_new_down = "    pan = {x:e.clientX, y:e.clientY, px:view.panX||0, py:view.panY||0};  /* 补丁145：屏幕像素平移 */"
rep(_old_down, _new_down, 'p145-down')

# 3) applyCam：用相机 right/up 世界向量平移相机与 lookAt
_old_cam = r"""  var tx = view.tx||0, ty = view.ty||0;   /* 补丁129：Shift+右键平移量 */
  cameraP.position.set(px+tx, py+ty, pz);
  cameraO.position.set(px+tx, py+ty, pz);
  cameraP.up.set(0, 1, 0); cameraO.up.set(0, 1, 0);
  var _cy = (PROF_SRC === 'q') ? rotCamY() : P.H*0.5;
  cameraP.lookAt(tx, _cy+ty, 0); cameraO.lookAt(tx, _cy+ty, 0);"""
_new_cam = r"""  /* 补丁145：屏幕像素平移 → 世界位移。right=(sin az,0,−cos az)（绕 Y 轴的水平右向），
     up 由 forward×right 得到（forward = 目标−相机）。鼠标右/下移 ⇒ 场景同向 ⇒ 相机反向。 */
  var _cy = (PROF_SRC === 'q') ? rotCamY() : P.H*0.5;
  var kp = view.dist * 0.0016;
  var sxa = (view.panX||0)*kp, sya = (view.panY||0)*kp;
  var Rx = Math.sin(view.az), Ry = 0, Rz = -Math.cos(view.az);   /* 屏幕右 */
  var fx = -px, fy = _cy - py, fz = -pz;                          /* forward */
  var fl = Math.sqrt(fx*fx + fy*fy + fz*fz) || 1; fx/=fl; fy/=fl; fz/=fl;
  /* up = forward × right （右手系：屏幕上） */
  var Ux = fy*Rz - fz*Ry, Uy = fz*Rx - fx*Rz, Uz = fx*Ry - fy*Rx;
  var ul = Math.sqrt(Ux*Ux + Uy*Uy + Uz*Uz) || 1; Ux/=ul; Uy/=ul; Uz/=ul;
  /* 场景右移 sxa / 下移 sya ⇒ 相机沿 −right·sxa + up·sya 移（图形跟手） */
  var ox = -Rx*sxa + Ux*sya, oy = -Ry*sxa + Uy*sya, oz = -Rz*sxa + Uz*sya;
  cameraP.position.set(px+ox, py+oy, pz+oz);
  cameraO.position.set(px+ox, py+oy, pz+oz);
  cameraP.up.set(0, 1, 0); cameraO.up.set(0, 1, 0);
  cameraP.lookAt(ox, _cy+oy, oz); cameraO.lookAt(ox, _cy+oy, oz);"""
rep(_old_cam, _new_cam, 'p145-cam')

# 4) setView 复位清 panX/panY（保留旧 tx/ty 清零以兼容）
_old_view = "  view.tx = 0; view.ty = 0;   /* 补丁129：视角复位也清平移 */"
_new_view = "  view.tx = 0; view.ty = 0; view.panX = 0; view.panY = 0;   /* 补丁145：视角复位清屏幕平移 */"
rep(_old_view, _new_view, 'p145-view')

io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('patch145 applied, chars=', len(s))
