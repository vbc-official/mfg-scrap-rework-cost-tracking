<#
.SYNOPSIS
PowerShell runner for standalone skill repository mfg-scrap-rework-cost-tracking.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/mfg-scrap-rework-cost-tracking'
)

$ErrorActionPreference = 'Stop'
$SkillId = '293'
$SkillSlug = 'mfg-scrap-rework-cost-tracking'
$RepoUrl = 'https://github.com/vbc-official/mfg-scrap-rework-cost-tracking.git'

$RequiredInputs = @(
    @{ Field = 'Dữ liệu sản lượng lỗi hằng ngày'; Detail = 'Số lượng hàng loại bỏ hoàn toàn (Scrap) và số lượng hàng cần sửa lại (Rework) theo từng công đoạn, mã lỗi.' },
    @{ Field = 'Định mức giá thành bán thành phẩm'; Detail = 'Giá trị nguyên vật liệu và chi phí chế biến lũy kế tính đến công đoạn phát sinh lỗi.' },
    @{ Field = 'Nhật ký giờ công sửa hàng (Rework Hours)'; Detail = 'Số giờ công nhân, giờ máy tiêu tốn thêm để tháo dỡ, phân loại, sửa chữa và kiểm tra lại hàng lỗi.' },
    @{ Field = 'Doanh thu thu hồi từ bán phế liệu'; Detail = 'Giá trị bán thanh lý phế liệu (nhựa, kim loại, giấy) thu hồi được.' }
)
$Checklist = @(
    'Quy trình Kiểm soát sản phẩm không phù hợp (NCR) và hướng dẫn phân biệt Scrap / Rework.',
    'Biểu mẫu Phiếu ghi nhận Scrap & Giờ công Rework hằng ngày theo từng chuyền và mã lỗi.',
    'Bảng tính Chi phí chất lượng kém (COPQ Report) hằng tháng quy đổi thành tiền cụ thể.',
    'Quy trình kiểm tra lại 100% đối với hàng Rework và biên bản hủy phế phẩm có xác nhận liên phòng ban.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Kiểm soát tỷ lệ phế phẩm, tái chế (Rework) và hạch toán chi phí lỗi'
            Category = 'Sản xuất, Chất lượng, ISO & An toàn'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
