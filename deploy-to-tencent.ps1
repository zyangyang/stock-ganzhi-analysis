# 单票预测系统 - 一键部署到腾讯云
# 使用方法: .\deploy-to-tencent.ps1
# 此脚本会自动完成文件上传和远程部署

param(
    [string]$ServerIP = "62.234.73.144",
    [string]$User = "ubuntu",
    [string]$RemotePath = "/opt/danpiao-prediction"
)

$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "单票预测系统 - 一键部署到腾讯云" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "服务器: ${User}@${ServerIP}" -ForegroundColor Yellow
Write-Host "远程路径: $RemotePath" -ForegroundColor Yellow
Write-Host "项目路径: $projectRoot" -ForegroundColor Yellow
Write-Host ""

# 步骤 1: 检查依赖
Write-Host "[1/6] 检查依赖..." -ForegroundColor Green
$hasScp = Get-Command scp -ErrorAction SilentlyContinue
$hasSsh = Get-Command ssh -ErrorAction SilentlyContinue

if (-not $hasScp -or -not $hasSsh) {
    Write-Host "错误: 未找到 scp 或 ssh 命令" -ForegroundColor Red
    Write-Host "Windows 10/11 通常已内置 OpenSSH 客户端。" -ForegroundColor Yellow
    Write-Host "如未安装，请运行: Add-WindowsCapability -Online -Name OpenSSH.Client~~~~0.0.1.0" -ForegroundColor Yellow
    exit 1
}
Write-Host "✓ 依赖检查通过" -ForegroundColor Green
Write-Host ""

# 步骤 2: 创建临时压缩包
Write-Host "[2/6] 准备上传文件..." -ForegroundColor Green
$tempDir = Join-Path $env:TEMP "danpiao-deploy-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
$uploadArchive = "$tempDir\danpiao-prediction.tar.gz"

New-Item -ItemType Directory -Force -Path $tempDir | Out-Null

Write-Host "正在压缩项目文件..." -ForegroundColor Yellow

# 创建临时排除列表文件
$excludeFile = "$tempDir\exclude.txt"
@"
__pycache__
*.pyc
*.pyo
.git
node_modules
.env
.env.local
*.egg-info
.trae
.claude
venv
*.db-shm
*.db-wal
"@ | Set-Content -Path $excludeFile -Encoding UTF8

# 使用 7z 或 tar 压缩（Windows 10+ 内置 tar）
try {
    # 使用 tar 命令（Windows 10 1803+ 内置）
    $tarArgs = @(
        "-czf", $uploadArchive,
        "--exclude=__pycache__",
        "--exclude=*.pyc",
        "--exclude=*.pyo",
        "--exclude=.git",
        "--exclude=node_modules",
        "--exclude=.env",
        "--exclude=.env.local",
        "--exclude=*.egg-info",
        "--exclude=.trae",
        "--exclude=.claude",
        "--exclude=venv",
        "--exclude=*.db-shm",
        "--exclude=*.db-wal",
        "-C", (Split-Path -Parent $projectRoot),
        (Split-Path -Leaf $projectRoot)
    )
    
    & tar @tarArgs
    
    if (-not (Test-Path $uploadArchive)) {
        throw "压缩失败"
    }
    
    Write-Host "✓ 项目文件压缩完成" -ForegroundColor Green
} catch {
    Write-Host "✗ 压缩失败: $_" -ForegroundColor Red
    Remove-Item -Recurse -Force $tempDir -ErrorAction SilentlyContinue
    exit 1
}
Write-Host ""

# 步骤 3: 上传文件到服务器
Write-Host "[3/6] 上传文件到服务器..." -ForegroundColor Green

# 创建远程目录
Write-Host "创建远程目录..." -ForegroundColor Yellow
ssh "${User}@${ServerIP}" "mkdir -p ${RemotePath}"
if ($LASTEXITCODE -ne 0) {
    Write-Host "错误: 无法连接到服务器" -ForegroundColor Red
    Write-Host "请检查：" -ForegroundColor Yellow
    Write-Host "  1. 服务器IP是否正确" -ForegroundColor Yellow
    Write-Host "  2. SSH 是否已配置（密钥或密码）" -ForegroundColor Yellow
    Write-Host "  3. 安全组是否开放22端口" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "首次连接需要输入密码: }^k/5%DzYv=7P)6" -ForegroundColor Cyan
    exit 1
}

# 上传压缩包
Write-Host "上传压缩包..." -ForegroundColor Yellow
scp $uploadArchive "${User}@${ServerIP}:~/danpiao-prediction.tar.gz"
if ($LASTEXITCODE -ne 0) {
    Write-Host "错误: 上传失败" -ForegroundColor Red
    Remove-Item -Recurse -Force $tempDir -ErrorAction SilentlyContinue
    exit 1
}

# 上传数据库文件（如果存在）
$dbPath = Join-Path $projectRoot "stocks.db"
if (Test-Path $dbPath) {
    Write-Host "上传数据库文件..." -ForegroundColor Yellow
    scp $dbPath "${User}@${ServerIP}:${RemotePath}/"
    Write-Host "✓ 数据库文件上传完成" -ForegroundColor Green
} else {
    Write-Host "⚠ 未找到 stocks.db，服务器将自动初始化" -ForegroundColor Yellow
}

Write-Host "✓ 文件上传完成" -ForegroundColor Green
Write-Host ""

# 步骤 4: 上传自动部署脚本
Write-Host "[4/6] 上传自动部署脚本..." -ForegroundColor Green
$autoDeployScript = Join-Path $projectRoot "deploy\auto-deploy.sh"
if (Test-Path $autoDeployScript) {
    scp $autoDeployScript "${User}@${ServerIP}:~/auto-deploy.sh"
    Write-Host "✓ 自动部署脚本上传完成" -ForegroundColor Green
} else {
    Write-Host "⚠ 未找到 auto-deploy.sh" -ForegroundColor Yellow
}
Write-Host ""

# 步骤 5: 远程执行部署
Write-Host "[5/6] 执行远程部署..." -ForegroundColor Green
Write-Host "此步骤可能需要几分钟，请耐心等待..." -ForegroundColor Yellow
Write-Host ""

ssh "${User}@${ServerIP}" @"
echo '正在解压项目文件...'
cd ${RemotePath}
tar -xzf ~/danpiao-prediction.tar.gz --strip-components=1 2>/dev/null || echo '使用已有项目文件'

echo '设置脚本权限...'
chmod +x ${RemotePath}/deploy/auto-deploy.sh 2>/dev/null || true

echo '执行自动部署...'
bash ~/auto-deploy.sh
"@

if ($LASTEXITCODE -ne 0) {
    Write-Host "⚠ 远程部署可能遇到问题" -ForegroundColor Yellow
    Write-Host "请 SSH 登录服务器手动检查:" -ForegroundColor Yellow
    Write-Host "  ssh ${User}@${ServerIP}" -ForegroundColor White
    Write-Host "  cd ${RemotePath}" -ForegroundColor White
    Write-Host "  sudo journalctl -u danpiao-api -f" -ForegroundColor White
} else {
    Write-Host "✓ 远程部署完成" -ForegroundColor Green
}
Write-Host ""

# 步骤 6: 清理临时文件
Write-Host "[6/6] 清理临时文件..." -ForegroundColor Green
Remove-Item -Recurse -Force $tempDir -ErrorAction SilentlyContinue
Write-Host "✓ 清理完成" -ForegroundColor Green
Write-Host ""

# 输出结果
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "部署完成!" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "访问地址:" -ForegroundColor Green
Write-Host "  首页:         http://${ServerIP}/" -ForegroundColor White
Write-Host "  单票预测:     http://${ServerIP}/danpiao" -ForegroundColor White
Write-Host "  登录页:       http://${ServerIP}/login" -ForegroundColor White
Write-Host "  管理后台:     http://${ServerIP}/admin" -ForegroundColor White
Write-Host "  API 文档:     http://${ServerIP}/docs" -ForegroundColor White
Write-Host "  健康检查:     http://${ServerIP}/health" -ForegroundColor White
Write-Host ""
Write-Host "验证服务:" -ForegroundColor Green
Write-Host "  本地测试: curl http://${ServerIP}/health" -ForegroundColor White
Write-Host ""
Write-Host "常用管理命令:" -ForegroundColor Green
Write-Host "  SSH 登录:     ssh ${User}@${ServerIP}" -ForegroundColor White
Write-Host "  查看状态:     sudo systemctl status danpiao-api" -ForegroundColor White
Write-Host "  重启服务:     sudo systemctl restart danpiao-api" -ForegroundColor White
Write-Host "  查看日志:     sudo journalctl -u danpiao-api -f" -ForegroundColor White
Write-Host ""
Write-Host "注意事项:" -ForegroundColor Yellow
Write-Host "  1. 确保腾讯云安全组已开放 80 端口" -ForegroundColor White
Write-Host "  2. 首次访问可能需要等待几秒让服务完全启动" -ForegroundColor White
Write-Host "  3. 如有域名，请配置 DNS 解析后修改 CORS_ORIGINS" -ForegroundColor White
Write-Host ""
