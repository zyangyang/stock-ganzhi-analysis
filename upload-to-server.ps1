# 单票预测系统 - 上传到腾讯云服务器脚本
# 使用方法：
#   .\upload-to-server.ps1 -ServerIP "你的服务器IP" -User "ubuntu"
# 示例：
#   .\upload-to-server.ps1 -ServerIP "62.234.73.144" -User "ubuntu"

param(
    [Parameter(Mandatory=$true)]
    [string]$ServerIP,
    
    [Parameter(Mandatory=$false)]
    [string]$User = "ubuntu",
    
    [Parameter(Mandatory=$false)]
    [string]$RemotePath = "/opt/danpiao-prediction"
)

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectName = Split-Path -Leaf $projectRoot

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "单票预测系统 - 上传到腾讯云" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "项目路径: $projectRoot" -ForegroundColor Yellow
Write-Host "服务器: ${User}@${ServerIP}" -ForegroundColor Yellow
Write-Host "远程路径: $RemotePath" -ForegroundColor Yellow
Write-Host ""

# 检查依赖
Write-Host "[1/4] 检查依赖..." -ForegroundColor Green
$hasScp = Get-Command scp -ErrorAction SilentlyContinue
$hasSsh = Get-Command ssh -ErrorAction SilentlyContinue

if (-not $hasScp -or -not $hasSsh) {
    Write-Host "错误: 未找到 scp 或 ssh 命令" -ForegroundColor Red
    Write-Host "请安装 OpenSSH 客户端" -ForegroundColor Red
    exit 1
}
Write-Host "✓ 依赖检查通过" -ForegroundColor Green

# 创建远程目录
Write-Host ""
Write-Host "[2/4] 创建远程目录..." -ForegroundColor Green
ssh "${User}@${ServerIP}" "mkdir -p ${RemotePath}"
if ($LASTEXITCODE -ne 0) {
    Write-Host "错误: 无法连接到服务器" -ForegroundColor Red
    Write-Host "请检查：" -ForegroundColor Yellow
    Write-Host "  1. 服务器IP是否正确" -ForegroundColor Yellow
    Write-Host "  2. SSH 是否已配置（密钥或密码）" -ForegroundColor Yellow
    Write-Host "  3. 安全组是否开放22端口" -ForegroundColor Yellow
    exit 1
}
Write-Host "✓ 远程目录创建成功" -ForegroundColor Green

# 上传项目文件
Write-Host ""
Write-Host "[3/4] 上传项目文件..." -ForegroundColor Green

# 排除不需要上传的文件
$excludePatterns = @(
    "__pycache__",
    "*.pyc",
    "*.pyo",
    "*.db",
    "*.db.backup*",
    ".git",
    "node_modules",
    ".env",
    ".env.local"
)

$excludeArgs = ""
foreach ($pattern in $excludePatterns) {
    $excludeArgs += "--exclude=$pattern "
}

Write-Host "正在上传项目文件..." -ForegroundColor Yellow
rsync -avz --progress $excludeArgs "$projectRoot/" "${User}@${ServerIP}:${RemotePath}/"

if ($LASTEXITCODE -ne 0) {
    Write-Host "警告: rsync 不可用，使用 scp 上传..." -ForegroundColor Yellow
    scp -r "$projectRoot/" "${User}@${ServerIP}:${RemotePath}/"
}

Write-Host "✓ 项目文件上传完成" -ForegroundColor Green

# 上传数据库文件（单独上传）
Write-Host ""
Write-Host "[4/4] 上传数据库文件..." -ForegroundColor Green
$dbPath = Join-Path $projectRoot "stocks.db"

if (Test-Path $dbPath) {
    Write-Host "找到数据库文件，正在上传..." -ForegroundColor Yellow
    scp "$dbPath" "${User}@${ServerIP}:${RemotePath}/"
    Write-Host "✓ 数据库文件上传完成" -ForegroundColor Green
} else {
    Write-Host "⚠ 未找到 stocks.db 数据库文件" -ForegroundColor Yellow
    Write-Host "  服务器上需要手动导入数据或运行: python3 Scripts/init_database.py" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "上传完成!" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "下一步操作：" -ForegroundColor Yellow
Write-Host "  1. SSH 登录服务器: ssh ${User}@${ServerIP}" -ForegroundColor White
Write-Host "  2. 进入项目目录: cd ${RemotePath}" -ForegroundColor White
Write-Host "  3. 运行部署脚本: chmod +x deploy.sh && ./deploy.sh" -ForegroundColor White
Write-Host ""
Write-Host "或者手动部署：" -ForegroundColor Yellow
Write-Host "  cd ${RemotePath}" -ForegroundColor White
Write-Host "  pip3 install -e ." -ForegroundColor White
Write-Host "  cp .env.production .env" -ForegroundColor White
Write-Host "  nano .env  # 修改 CORS_ORIGINS" -ForegroundColor White
Write-Host "  python3 start_all.py" -ForegroundColor White
Write-Host ""
