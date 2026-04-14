 = 'E:\project\Smart child care\Smart child care\dataset\tmp_nutrition\xl\sharedStrings.xml'
 = 'E:\project\Smart child care\Smart child care\dataset\tmp_nutrition\xl\worksheets\sheet1.xml'
 = [xml](Get-Content -Raw )
 = New-Object System.Xml.XmlNamespaceManager(.NameTable)
.AddNamespace('ns','http://schemas.openxmlformats.org/spreadsheetml/2006/main')
 = @()
foreach ( in .SelectNodes('//ns:si',)) {
     = .SelectNodes('.//ns:t',)
     = ( | ForEach-Object { .InnerText }) -join ''
     += 
}
 = [xml](Get-Content -Raw )
 = New-Object System.Xml.XmlNamespaceManager(.NameTable)
.AddNamespace('ns','http://schemas.openxmlformats.org/spreadsheetml/2006/main')
function GetCellValue() {
    if (-not ) { return  }
     = .GetAttribute('t')
     = .SelectSingleNode('ns:v',)
    if (-not ) { return '' }
     = .InnerText
    if ( -eq 's') {
        return [[int]]
    }
    return 
}
 = .SelectNodes('//ns:sheetData/ns:row',)
 =  | Where-Object { .GetAttribute('r') -eq '1' }
 = @{}
foreach ( in .SelectNodes('ns:c',)) {
     = (.GetAttribute('r') -replace '\d+$','')
    [] = GetCellValue()
}
 = 'CHD0029'
 = -1
for ( = 0;  -lt .Count; ++) {
    if ([] -eq ) {  = ; break }
}
if ( -eq -1) { Write-Error 'Child index not found'; exit 1 }
 =  | Where-Object {
     = .GetAttribute('r')
     = .SelectSingleNode( ns:c[@r=A$rowNum],)
     -and .GetAttribute('t') -eq 's' -and .SelectSingleNode('ns:v',).InnerText -eq 
}
if (-not ) { Write-Error 'Child row not found'; exit 1 }
 = @{}
foreach ( in .SelectNodes('ns:c',)) {
     = (.GetAttribute('r') -replace '\d+$','')
    if (.ContainsKey()) {
        [[]] = GetCellValue()
    }
}
.GetEnumerator() | Sort-Object Key | ForEach-Object { Write-Output :  }
