"""vibe-k12 管线台桌面端：原生标题栏 + 内嵌 Web 页面 + 系统托盘 + 单实例。

风格对齐 TTS Gateway：
  - 自己的本机 Web 服务（FastAPI / uvicorn）绑定 127.0.0.1
  - 原生桌面窗口（PySide6 + QtWebEngine）承载同一套页面
  - 关闭窗口最小化到系统托盘；托盘菜单可打开工作台 / 浏览器 / 仓库 / 日志 / 退出
  - QLocalServer 单实例；重复启动会把已有窗口唤到前台
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Callable

# 必须在创建 QApplication 之前设置 WebEngine 参数
if sys.platform == "darwin":
    os.environ.setdefault("QTWEBENGINE_CHROMIUM_FLAGS", "--disable-gpu --disable-logging")

from PySide6.QtCore import QEvent, QPointF, QRect, QRectF, QSize, Qt, QTimer, QUrl
from PySide6.QtGui import (
    QAction,
    QBrush,
    QColor,
    QDesktopServices,
    QFont,
    QGuiApplication,
    QIcon,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPalette,
    QPen,
    QPixmap,
    QPolygonF,
)
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWebEngineCore import QWebEnginePage, QWebEngineSettings
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QDialogButtonBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
    QSplashScreen,
    QSystemTrayIcon,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from . import config
from .service import ServiceError, StudioService

SINGLE_INSTANCE_NAME = "vibe12-pipeline-studio-desktop-v1"


# ---------------- 图标 / 启动画面 ----------------
def _rounded_gradient(rect: QRectF, colors: tuple[str, str, str]) -> QPainterPath:
    grad = QLinearGradient(rect.topLeft(), rect.bottomRight())
    grad.setColorAt(0.0, QColor(colors[0]))
    grad.setColorAt(0.55, QColor(colors[1]))
    grad.setColorAt(1.0, QColor(colors[2]))
    path = QPainterPath()
    path.addRoundedRect(rect, rect.width() * 0.25, rect.height() * 0.25)
    return path, grad


def make_logo_pixmap(size: int = 256, badge: bool = True) -> QPixmap:
    pm = QPixmap(size, size)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    m = size * 0.07
    rect = QRectF(m, m, size - 2 * m, size - 2 * m)
    path, grad = _rounded_gradient(rect, ("#3b82f6", "#4f6ef7", "#7b5cf0"))
    p.fillPath(path, QBrush(grad))

    # 管线：两个节点 + 播放箭头
    pen = QPen(QColor(255, 255, 255, 150))
    pen.setWidthF(size * 0.045)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    p.setPen(pen)
    p.drawLine(QPointF(size * 0.27, size * 0.52), QPointF(size * 0.67, size * 0.52))

    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(255, 255, 255))
    p.drawEllipse(QPointF(size * 0.29, size * 0.52), size * 0.09, size * 0.09)
    p.setBrush(QColor(255, 255, 255, 235))
    p.drawEllipse(QPointF(size * 0.50, size * 0.52), size * 0.09, size * 0.09)

    poly = QPolygonF([
        QPointF(size * 0.64, size * 0.35),
        QPointF(size * 0.82, size * 0.52),
        QPointF(size * 0.64, size * 0.69),
    ])
    p.setBrush(QColor(255, 255, 255))
    p.drawPolygon(poly)

    if badge:
        p.setPen(QPen(QColor(255, 255, 255), size * 0.03))
        p.setBrush(QColor("#4ade80"))
        p.drawEllipse(QPointF(size * 0.80, size * 0.21), size * 0.072, size * 0.072)
    p.end()
    return pm


def make_splash_pixmap() -> QPixmap:
    W, H = 760, 430
    pm = QPixmap(W, H)
    pm.fill(QColor("#f5f9ff"))
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    grad = QLinearGradient(0, 0, W, H)
    grad.setColorAt(0.0, QColor("#e8f1ff"))
    grad.setColorAt(0.52, QColor("#f9fbff"))
    grad.setColorAt(1.0, QColor("#edf3ff"))
    p.fillRect(0, 0, W, H, QBrush(grad))

    # 顶部装饰
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(43, 110, 240, 16))
    p.drawEllipse(QPointF(W - 60, 30), 190, 150)
    p.setBrush(QColor(123, 92, 240, 12))
    p.drawEllipse(QPointF(40, H - 20), 160, 130)

    logo = make_logo_pixmap(96)
    p.drawPixmap(48, 56, logo)

    p.setPen(QColor("#16233a"))
    f_title = QFont("PingFang SC")
    f_title.setPixelSize(29)
    f_title.setWeight(QFont.Weight.Bold)
    p.setFont(f_title)
    p.drawText(168, 96, config.APP_NAME)

    p.setPen(QColor("#657794"))
    f_sub = QFont("PingFang SC")
    f_sub.setPixelSize(14)
    p.setFont(f_sub)
    p.drawText(169, 126, "视频制作全流程 · 分系列制作历史 · Web + 桌面 + 系统托盘")

    # 功能标签
    tags = ["Web 页面", "本地桌面端", "系统托盘", "单实例服务", "左→右管线"]
    x = 52
    f_tag = QFont("PingFang SC")
    f_tag.setPixelSize(12)
    f_tag.setWeight(QFont.Weight.DemiBold)
    p.setFont(f_tag)
    for t in tags:
        w = 112 if len(t) <= 5 else 132
        r = QRectF(x, 184, w, 30)
        path = QPainterPath()
        path.addRoundedRect(r, 15, 15)
        p.fillPath(path, QColor(255, 255, 255, 210))
        p.setPen(QPen(QColor("#cfdcf0"), 1))
        p.drawPath(path)
        p.setPen(QColor("#3c5a83"))
        p.drawText(r, Qt.AlignmentFlag.AlignCenter, t)
        p.setPen(Qt.PenStyle.NoPen)
        x += w + 9

    # 三行能力说明
    p.setPen(QColor("#536886"))
    f_desc = QFont("PingFang SC")
    f_desc.setPixelSize(13)
    p.setFont(f_desc)
    lines = [
        "• 管线用代码记录：每个阶段的输入、输出、参数、注意事项与命令",
        "• 制作历史按系列分组：剧本 / 成片 / 封面 / 发布文档 / NAS 备份",
        "• 点击任意阶段查看细节；选中一期即可看本期真实参数",
    ]
    y = 255
    for line in lines:
        p.drawText(56, y, line)
        y += 27

    p.setPen(QColor("#8f9eb4"))
    f_foot = QFont("PingFang SC")
    f_foot.setPixelSize(11)
    p.setFont(f_foot)
    p.drawText(56, H - 54, f"本机单实例服务 · {config.SERVICE_ID} v{config.APP_VERSION}")
    p.end()
    return pm


# ---------------- 自定义 WebPage：外链走系统浏览器 ----------------
class StudioPage(QWebEnginePage):
    def acceptNavigationRequest(self, url: QUrl, nav_type, is_main_frame: bool) -> bool:  # noqa: N802
        link_type = getattr(QWebEnginePage, "NavigationTypeLinkClicked", None)
        if link_type is None and hasattr(QWebEnginePage, "NavigationType"):
            link_type = getattr(QWebEnginePage.NavigationType, "NavigationTypeLinkClicked", None)
        host = url.host()
        if nav_type == link_type and host not in ("127.0.0.1", "localhost", ""):
            QDesktopServices.openUrl(url)
            return False
        return super().acceptNavigationRequest(url, nav_type, is_main_frame)


class LogDialog(QDialog):
    def __init__(self, service: StudioService, parent=None) -> None:
        super().__init__(parent)
        self.service = service
        self.setWindowTitle(f"{config.APP_NAME} · 服务日志")
        self.resize(820, 520)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(10)

        tip = QLabel(f"日志文件：{service.log_path}")
        tip.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        tip.setStyleSheet("color:#5d708a;font-size:12px;")
        layout.addWidget(tip)

        self.text = QTextEdit()
        self.text.setReadOnly(True)
        self.text.setStyleSheet(
            "QTextEdit{background:#0f1a2c;color:#d7e5fb;border:1px solid #cbd8ea;"
            "border-radius:10px;padding:10px;font-family:Menlo,Monaco,monospace;font-size:11px;}"
        )
        layout.addWidget(self.text, 1)

        row = QHBoxLayout()
        row.addStretch(1)
        btn_refresh = QPushButton("刷新")
        btn_refresh.clicked.connect(self.reload)
        btn_close = QPushButton("关闭")
        btn_close.clicked.connect(self.accept)
        row.addWidget(btn_refresh)
        row.addWidget(btn_close)
        layout.addLayout(row)
        self.reload()

    def reload(self) -> None:
        self.text.setPlainText(self.service.tail_log(400))
        bar = self.text.verticalScrollBar()
        bar.setValue(bar.maximum())


# ---------------- 主窗口 ----------------
class StudioWindow(QMainWindow):
    def __init__(self, service: StudioService, splash: QSplashScreen | None = None) -> None:
        super().__init__()
        self.service = service
        self.splash = splash
        self._really_quit = False
        self._tray_hint_shown = False
        self._started_ts = service.started_at
        self._last_health_ok = True

        self.setWindowTitle(config.APP_NAME)
        self.setWindowIcon(QIcon(make_logo_pixmap(256)))
        self.resize(1480, 940)
        self.setMinimumSize(1120, 720)

        central = QWidget(self)
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_header())
        root.addWidget(self._build_webview(), 1)

        self._setup_tray()
        self._setup_timers()

        self.view.load(QUrl(self.service.url + "/?desktop=1"))

    # ---------- header ----------
    def _build_header(self) -> QFrame:
        header = QFrame()
        header.setObjectName("desktopHeader")
        header.setFixedHeight(74)
        header.setStyleSheet(
            "QFrame#desktopHeader{"
            "background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #eaf2ff,stop:0.5 #f8fbff,stop:1 #eef4ff);"
            "border-bottom:1px solid #d2e0f6;}"
            "QLabel#appTitle{color:#16233a;font-size:19px;font-weight:800;}"
            "QLabel#appSub{color:#687894;font-size:12px;}"
            "QPushButton#headerBtn{background:rgba(255,255,255,0.85);color:#365175;border:1px solid #cfdbee;"
            "border-radius:9px;padding:6px 11px;font-size:12px;font-weight:700;}"
            "QPushButton#headerBtn:hover{background:#ffffff;color:#1e55c7;border-color:#b7cbed;}"
        )
        lay = QHBoxLayout(header)
        lay.setContentsMargins(20, 10, 18, 10)
        lay.setSpacing(12)

        logo = QLabel()
        logo.setPixmap(make_logo_pixmap(44))
        logo.setFixedSize(44, 44)
        lay.addWidget(logo)

        text_col = QVBoxLayout()
        text_col.setContentsMargins(0, 0, 0, 0)
        text_col.setSpacing(1)
        title = QLabel(config.APP_NAME)
        title.setObjectName("appTitle")
        sub = QLabel("视频制作全流程 · 分系列制作历史 · 本机单实例服务")
        sub.setObjectName("appSub")
        text_col.addWidget(title)
        text_col.addWidget(sub)
        lay.addLayout(text_col)
        lay.addStretch(1)

        self.lbl_status = QLabel("● 服务运行中")
        self.lbl_status.setStyleSheet(self._chip_ok_style())
        lay.addWidget(self.lbl_status)

        self.lbl_url = QLabel(f"Web  {config.HOST}:{self.service.port}")
        self.lbl_url.setStyleSheet(self._chip_style())
        lay.addWidget(self.lbl_url)

        self.lbl_uptime = QLabel("已运行 00:00:00")
        self.lbl_uptime.setStyleSheet(self._chip_style())
        lay.addWidget(self.lbl_uptime)

        btn_refresh = QPushButton("刷新数据")
        btn_refresh.setObjectName("headerBtn")
        btn_refresh.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_refresh.clicked.connect(self.refresh_data)
        lay.addWidget(btn_refresh)

        btn_web = QPushButton("浏览器打开")
        btn_web.setObjectName("headerBtn")
        btn_web.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_web.clicked.connect(self.open_web)
        lay.addWidget(btn_web)
        return header

    @staticmethod
    def _chip_style() -> str:
        return (
            "background:rgba(255,255,255,0.82);color:#365175;border:1px solid #cfdbee;"
            "border-radius:12px;padding:6px 10px;font-size:12px;font-weight:600;"
        )

    @staticmethod
    def _chip_ok_style() -> str:
        return (
            "background:rgba(230,247,239,0.92);color:#0b7f55;border:1px solid #bfe8d4;"
            "border-radius:12px;padding:6px 10px;font-size:12px;font-weight:600;"
        )

    @staticmethod
    def _chip_bad_style() -> str:
        return (
            "background:#fdecea;color:#a43831;border:1px solid #efc6c2;"
            "border-radius:12px;padding:6px 10px;font-size:12px;font-weight:600;"
        )

    # ---------- web view ----------
    def _build_webview(self) -> QWebEngineView:
        self.view = QWebEngineView()
        self.page = StudioPage(self.view)
        self.view.setPage(self.page)
        settings = self.view.settings()
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalStorageEnabled, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptEnabled, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.ScrollAnimatorEnabled, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.ShowScrollBars, True)
        self.view.setContextMenuPolicy(Qt.ContextMenuPolicy.DefaultContextMenu)
        self.view.loadFinished.connect(self._on_load_finished)
        return self.view

    # ---------- tray ----------
    def _setup_tray(self) -> None:
        self.tray = QSystemTrayIcon(QIcon(make_logo_pixmap(128)), self)
        self.tray.setToolTip(f"{config.APP_NAME} · {self.service.url}")
        menu = QMenu()

        act_open = QAction("打开工作台", self)
        act_open.triggered.connect(self.show_main)
        menu.addAction(act_open)
        menu.setDefaultAction(act_open)

        act_web = QAction("在浏览器中打开", self)
        act_web.triggered.connect(self.open_web)
        menu.addAction(act_web)

        act_copy = QAction("复制网页地址", self)
        act_copy.triggered.connect(self.copy_url)
        menu.addAction(act_copy)

        act_refresh = QAction("刷新数据", self)
        act_refresh.triggered.connect(self.refresh_data)
        menu.addAction(act_refresh)
        menu.addSeparator()

        act_repo = QAction("打开仓库目录", self)
        act_repo.triggered.connect(self.open_repo)
        menu.addAction(act_repo)

        act_log = QAction("查看本机服务日志", self)
        act_log.triggered.connect(self.show_log)
        menu.addAction(act_log)
        menu.addSeparator()

        act_quit = QAction("退出（停止本机服务）", self)
        act_quit.triggered.connect(self.quit_app)
        menu.addAction(act_quit)

        self.tray.setContextMenu(menu)
        self.tray.activated.connect(self._on_tray_activated)
        self.tray.show()

    def _on_tray_activated(self, reason) -> None:
        Trigger = getattr(QSystemTrayIcon, "ActivationReason", QSystemTrayIcon).Trigger
        DoubleClick = getattr(QSystemTrayIcon, "ActivationReason", QSystemTrayIcon).DoubleClick
        if reason in (Trigger, DoubleClick):
            if self.isVisible() and not self.isMinimized():
                self.hide()
            else:
                self.show_main()

    # ---------- timers ----------
    def _setup_timers(self) -> None:
        self._clock = QTimer(self)
        self._clock.setInterval(1000)
        self._clock.timeout.connect(self._tick_uptime)
        self._clock.start()

        self._health_timer = QTimer(self)
        self._health_timer.setInterval(5000)
        self._health_timer.timeout.connect(self._check_health)
        self._health_timer.start()

    def _tick_uptime(self) -> None:
        sec = max(0, int(time.time() - self._started_ts))
        h, rem = divmod(sec, 3600)
        m, s = divmod(rem, 60)
        self.lbl_uptime.setText(f"已运行 {h:02d}:{m:02d}:{s:02d}")

    def _check_health(self) -> None:
        ok = self.service.is_running()
        if ok != self._last_health_ok or not ok:
            self._last_health_ok = ok
            if ok:
                self.lbl_status.setText("● 服务运行中")
                self.lbl_status.setStyleSheet(self._chip_ok_style())
            else:
                self.lbl_status.setText("● 服务未响应")
                self.lbl_status.setStyleSheet(self._chip_bad_style())

    # ---------- actions ----------
    def show_main(self) -> None:
        if self.isMinimized():
            self.showNormal()
        self.show()
        self.raise_()
        self.activateWindow()

    def open_web(self) -> None:
        QDesktopServices.openUrl(QUrl(self.service.url + "/"))

    def copy_url(self) -> None:
        QGuiApplication.clipboard().setText(self.service.url + "/")
        self.tray.showMessage(config.APP_NAME, f"已复制网页地址：{self.service.url}/", QSystemTrayIcon.MessageIcon.Information, 2200)

    def refresh_data(self) -> None:
        self.lbl_status.setText("● 正在刷新…")
        self.lbl_status.setStyleSheet(self._chip_style())
        QApplication.processEvents()
        ok = self.service.refresh_data()
        if ok:
            self.view.reload()
            self.lbl_status.setText("● 服务运行中")
            self.lbl_status.setStyleSheet(self._chip_ok_style())
            self.tray.showMessage(config.APP_NAME, "已重新扫描仓库与制作历史", QSystemTrayIcon.MessageIcon.Information, 1800)
        else:
            self._last_health_ok = False
            self.lbl_status.setText("● 刷新失败")
            self.lbl_status.setStyleSheet(self._chip_bad_style())
            self.tray.showMessage(config.APP_NAME, "刷新失败：本机服务没有响应", QSystemTrayIcon.MessageIcon.Warning, 2500)

    def open_repo(self) -> None:
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(config.REPO_ROOT)))

    def show_log(self) -> None:
        dlg = LogDialog(self.service, self)
        dlg.exec()

    def quit_app(self) -> None:
        self._really_quit = True
        self.service.stop()
        self.tray.hide()
        QApplication.quit()

    # ---------- events ----------
    def closeEvent(self, event) -> None:  # noqa: N802
        if self._really_quit:
            self.service.stop()
            event.accept()
            return
        event.ignore()
        self.hide()
        if not self._tray_hint_shown:
            self._tray_hint_shown = True
            self.tray.showMessage(
                config.APP_NAME,
                "已最小化到系统托盘，管线台仍在后台运行。右键托盘图标可打开、刷新或退出。",
                QSystemTrayIcon.MessageIcon.Information,
                2800,
            )

    def _on_load_finished(self, ok: bool) -> None:
        if not ok:
            self.view.setHtml(
                "<html><body style='font-family:-apple-system,PingFang SC;background:#f3f7fc;color:#16233a;padding:40px'>"
                "<h2>页面加载失败</h2><p>本机服务可能刚启动或已退出，请点击左上角「刷新数据」重试。</p></body></html>"
            )
            return
        target = None
        if getattr(self, "_capture_path", None):
            target = self._do_capture
        if getattr(self, "_selftest", False):
            target = self._do_selftest
        if target:
            self._poll_ready(target, 0)

    def _poll_ready(self, callback: Callable[[], None], tries: int = 0) -> None:
        """等页面把 /api/overview 拉回来并渲染出阶段卡片后，再截图 / 自检。"""
        js = "document.querySelectorAll('.stage-card').length + document.querySelectorAll('.ep-card').length"

        def on_value(value) -> None:
            try:
                ready = int(value or 0) >= 2
            except (TypeError, ValueError):
                ready = False
            if ready:
                QTimer.singleShot(550, callback)
            elif tries < 80:
                QTimer.singleShot(250, lambda: self._poll_ready(callback, tries + 1))
            else:
                print("POLL_READY_TIMEOUT", flush=True)
                callback()

        try:
            self.view.page().runJavaScript(js, on_value)
        except Exception:  # noqa: BLE001
            callback()

    def _do_capture(self) -> None:
        path = Path(self._capture_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        pm = self.grab()
        if pm.isNull() or pm.width() < 10:
            # 某些 macOS 版本 QWidget.grab 抓不到 WebEngine 合成层，用屏幕抓取兜底
            screen = self.screen() or QGuiApplication.primaryScreen()
            if screen:
                pm = screen.grabWindow(self.winId())
        pm.save(str(path))
        print(f"CAPTURE_OK {path} {pm.width()}x{pm.height()}", flush=True)
        QTimer.singleShot(200, self.quit_app)

    def _do_selftest(self) -> None:
        js = (
            "JSON.stringify({"
            "title: document.title,"
            "stages: document.querySelectorAll('.stage-card').length,"
            "episodes: document.querySelectorAll('.ep-card').length,"
            "series: document.querySelectorAll('#seriesStrip .series-chip').length,"
            "hasHeader: !!document.querySelector('.brand-title'),"
            "hasSheet: !!document.querySelector('.site-footer')"
            "})"
        )
        self.view.page().runJavaScript(js, self._selftest_cb)

    def _selftest_cb(self, result) -> None:
        try:
            data = json.loads(result) if isinstance(result, str) else {"raw": result}
        except Exception:  # noqa: BLE001
            data = {"raw": result}
        ok = (
            isinstance(data, dict)
            and data.get("title") == config.APP_NAME
            and data.get("stages", 0) >= 1
            and data.get("episodes", 0) >= 1
            and data.get("series", 0) >= 1
        )
        print("SELFTEST_" + ("OK" if ok else "FAIL") + " " + json.dumps(data, ensure_ascii=False), flush=True)
        print(f"SELFTEST_TRAY {getattr(self.tray, 'isVisible', lambda: False)()}", flush=True)
        QTimer.singleShot(200, self.quit_app)


# ---------------- 启动 ----------------
def _parse_args(argv: list[str]) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=config.APP_NAME)
    ap.add_argument("--no-splash", action="store_true", help="不显示启动画面")
    ap.add_argument("--capture", default=None, help="界面加载完成后截图保存到指定路径并退出")
    ap.add_argument("--selftest", action="store_true", help="界面加载后自检并退出")
    return ap.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(sys.argv[1:] if argv is None else argv)

    try:
        QApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts, True)
    except Exception:  # noqa: BLE001
        pass
    app = QApplication(sys.argv[:1])
    app.setApplicationName(config.APP_NAME)
    app.setApplicationDisplayName(config.APP_NAME)
    app.setOrganizationName("vibe-k12")
    app.setQuitOnLastWindowClosed(False)
    app.setWindowIcon(QIcon(make_logo_pixmap(256)))

    # 单实例：已有桌面端在运行就直接唤到前台
    sock = QLocalSocket()
    sock.connectToServer(SINGLE_INSTANCE_NAME)
    if sock.waitForConnected(260):
        sock.write(b"show")
        sock.flush()
        sock.waitForBytesWritten(300)
        sock.disconnectFromServer()
        return 0

    QLocalServer.removeServer(SINGLE_INSTANCE_NAME)
    local_server = QLocalServer()
    local_server.listen(SINGLE_INSTANCE_NAME)
    windows: list[StudioWindow] = []

    def on_new_connection() -> None:
        client = local_server.nextPendingConnection()
        if client is not None:
            client.readAll()
            client.disconnectFromServer()
        if windows:
            windows[0].show_main()

    local_server.newConnection.connect(on_new_connection)

    splash = None
    if not args.no_splash and not args.capture and not args.selftest:
        splash = QSplashScreen(make_splash_pixmap())
        splash.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)
        splash.show()
        splash.showMessage("正在启动本机服务…", Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom, QColor("#6a7c96"))
        app.processEvents()

    service = StudioService()
    try:
        service.ensure_started()
    except ServiceError as e:
        if splash:
            splash.close()
        QMessageBox.critical(None, config.APP_NAME, f"无法启动本机服务：\n\n{e}")
        return 1

    if splash:
        splash.showMessage("本机服务已就绪，正在载入工作台…", Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom, QColor("#6a7c96"))
        app.processEvents()

    health = service.health(service.port) if service.port else None
    if health and not health.get("repo_exists") and not args.selftest and not args.capture:
        QMessageBox.warning(
            None,
            config.APP_NAME,
            f"找不到 vibe-k12 仓库：\n{config.REPO_ROOT}\n\n"
            f"请把仓库路径写入：\n{config.DATA_DIR / 'repo.txt'}\n"
            "或设置环境变量 VIBE_STUDIO_ROOT 后重新打开。",
        )

    window = StudioWindow(service, splash)
    window._capture_path = args.capture
    window._selftest = args.selftest
    windows.append(window)
    window.show()
    window.raise_()
    window.activateWindow()
    if splash:
        splash.finish(window)

    app.aboutToQuit.connect(service.stop)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())