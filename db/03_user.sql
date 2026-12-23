-- =====================================================================
-- vibe-k12 · 应用专用数据库账号与授权
-- 目标环境：MariaDB 10.11（root@localhost 执行）
-- ⚠ 执行前：把 CHANGE_ME_BEFORE_EXECUTE 换成你自己的强密码（至少 16 位），
--    并同步写入 Mac 端配置；不要把真实密码提交到 git。
-- 说明：
--   * vibe_k12_app 只能 SELECT/INSERT/UPDATE/DELETE，不能 DROP/ALTER/CREATE USER；
--   * 'localhost' 供 NAS 本机（socket / phpMyAdmin）使用，'%' 供 Mac 局域网连接；
--     如果只想允许家里网段，可把 '%' 改成 '192.168.50.%' 或具体客户端 IP。
-- =====================================================================

CREATE USER IF NOT EXISTS 'vibe_k12_app'@'localhost' IDENTIFIED BY 'CHANGE_ME_BEFORE_EXECUTE';
CREATE USER IF NOT EXISTS 'vibe_k12_app'@'%'         IDENTIFIED BY 'CHANGE_ME_BEFORE_EXECUTE';

GRANT SELECT, INSERT, UPDATE, DELETE ON `vibe_k12`.* TO 'vibe_k12_app'@'localhost';
GRANT SELECT, INSERT, UPDATE, DELETE ON `vibe_k12`.* TO 'vibe_k12_app'@'%';

FLUSH PRIVILEGES;

-- 可选：核对账号与授权（应看到两个 host 均只有 DML 权限）
-- SELECT user, host FROM mysql.user WHERE user = 'vibe_k12_app';
-- SHOW GRANTS FOR 'vibe_k12_app'@'localhost';
-- SHOW GRANTS FOR 'vibe_k12_app'@'%';
