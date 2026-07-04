# Chirp-CDMA 雷达系统 - 一键提交到 GitHub 脚本
# 作者: ed-gjd

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Chirp-CDMA Radar - GitHub 提交工具" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 检查是否已在项目目录
$currentPath = Get-Location
Write-Host "当前目录: $currentPath" -ForegroundColor Yellow
Write-Host ""

# 1. 初始化 Git（如果还没初始化）
if (-not (Test-Path ".git")) {
    Write-Host "[1/7] 初始化 Git 仓库..." -ForegroundColor Green
    git init
    if ($LASTEXITCODE -eq 0) {
        Write-Host "    ✓ Git 初始化完成" -ForegroundColor Green
    } else {
        Write-Host "    ✗ Git 初始化失败" -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "[1/7] Git 仓库已存在，跳过初始化" -ForegroundColor Yellow
}

Write-Host ""

# 2. 配置用户信息
Write-Host "[2/7] 配置 Git 用户信息..." -ForegroundColor Green
git config user.name "ed-gjd"
Write-Host "    ✓ 用户名: ed-gjd" -ForegroundColor Green
git config user.email "ed-gjd@users.noreply.github.com"
Write-Host "    ✓ 邮箱已设置" -ForegroundColor Green

Write-Host ""

# 3. 添加所有文件
Write-Host "[3/7] 添加所有文件..." -ForegroundColor Green
git add .
Write-Host "    ✓ 文件已添加" -ForegroundColor Green

Write-Host ""

# 4. 创建提交
Write-Host "[4/7] 创建 Git 提交..." -ForegroundColor Green
git commit -m "Initial commit: Chirp-CDMA radar ranging system

Features:
- Chirp signal generation (linear frequency modulation)
- PN code generator (m-sequence, Gold codes, orthogonal codes)
- Chirp-CDMA modulation and demodulation
- Pulse compression and matched filtering
- Range estimation and multi-user ranging
- Synchronization (coarse, fine, Doppler estimation)
- Post-processing (filtering, averaging)
- Example scripts for basic and multi-user usage"

if ($LASTEXITCODE -eq 0) {
    Write-Host "    ✓ 提交创建完成" -ForegroundColor Green
} else {
    Write-Host "    注意: 可能已经有提交了，继续..." -ForegroundColor Yellow
}

Write-Host ""

# 5. 添加远程仓库
Write-Host "[5/7] 添加远程仓库..." -ForegroundColor Green
git remote get-url origin > $null 2>&1
if ($LASTEXITCODE -ne 0) {
    git remote add origin https://github.com/ed-gjd/chirp-cdma-radar.git
    Write-Host "    ✓ 远程仓库已添加: https://github.com/ed-gjd/chirp-cdma-radar.git" -ForegroundColor Green
} else {
    Write-Host "    ✓ 远程仓库已存在" -ForegroundColor Yellow
}

Write-Host ""

# 6. 切换到 main 分支
Write-Host "[6/7] 设置 main 分支..." -ForegroundColor Green
git branch -M main
Write-Host "    ✓ 已切换到 main 分支" -ForegroundColor Green

Write-Host ""

# 7. 推送到 GitHub
Write-Host "[7/7] 推送到 GitHub..." -ForegroundColor Green
Write-Host ""
Write-Host "========================================" -ForegroundColor Yellow
Write-Host "  ⚠️  重要提示" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Yellow
Write-Host ""
Write-Host "在继续之前，请确保：" -ForegroundColor Yellow
Write-Host "1. 你已在 GitHub 创建仓库: https://github.com/new" -ForegroundColor White
Write-Host "   - 仓库名称: chirp-cdma-radar" -ForegroundColor White
Write-Host "   - 公开仓库 (Public)" -ForegroundColor White
Write-Host "   - 不要添加 README、.gitignore、License" -ForegroundColor White
Write-Host ""
Write-Host "2. 你已登录 GitHub（可能需要输入用户名和密码/PAT）" -ForegroundColor White
Write-Host ""

$confirm = Read-Host "确认已创建仓库，继续推送? (y/n)"

if ($confirm -eq "y" -or $confirm -eq "Y" -or $confirm -eq "") {
    Write-Host ""
    Write-Host "正在推送..." -ForegroundColor Cyan
    git push -u origin main

    if ($LASTEXITCODE -eq 0) {
        Write-Host ""
        Write-Host "========================================" -ForegroundColor Green
        Write-Host "  ✓ 推送成功！" -ForegroundColor Green
        Write-Host "========================================" -ForegroundColor Green
        Write-Host ""
        Write-Host "访问你的仓库: https://github.com/ed-gjd/chirp-cdma-radar" -ForegroundColor Cyan
        Write-Host ""
    } else {
        Write-Host ""
        Write-Host "========================================" -ForegroundColor Red
        Write-Host "  ✗ 推送失败" -ForegroundColor Red
        Write-Host "========================================" -ForegroundColor Red
        Write-Host ""
        Write-Host "常见问题解决:" -ForegroundColor Yellow
        Write-Host "1. 检查仓库是否已创建: https://github.com/ed-gjd/chirp-cdma-radar" -ForegroundColor White
        Write-Host "2. 检查你的 GitHub 登录状态" -ForegroundColor White
        Write-Host "3. 如果需要 Personal Access Token，请从这里创建:" -ForegroundColor White
        Write-Host "   https://github.com/settings/tokens" -ForegroundColor Cyan
        Write-Host ""
    }
} else {
    Write-Host ""
    Write-Host "已取消。请先在 GitHub 创建仓库后重新运行此脚本。" -ForegroundColor Yellow
    Write-Host ""
}

Write-Host ""
Write-Host "按任意键退出..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

