import xml.etree.ElementTree as ET
import os
from EntityParse import *
import CodeTemplate
import shutil

entities_xml = "D:\KBEngine\KBEngine-Nex-master\Myserver\scripts/entities.xml"
entity_defs = "D:\KBEngine\KBEngine-Nex-master\Myserver\scripts\entity_defs"
errors_xml = "D:/KBEngine/KBEngine-Nex-master/kbe/res/server/server_errors_defaults.xml"

export_dir = "D:\Godot_KBE_SDK_Project\Plugins\KBE/"  # SDK导出目录
copy_dir = "D:\GodotProjectTest\Script\Plugins\KBE/"  # 有时需要批量改动代码模板，用项目中的路径复制到这个脚本存起来

m_Entities = {}

m_CopyCodeTemplateStr = """
class {0}(CodeTemplate):
	m_Path = "{0}.gd"
	m_Code = {1}"""
m_IgnoreLst = [
	'ServerErrorDescrs.gd',
]

def ParseEntitiesXml(path):
	# 解析 XML 文件
	tree = ET.parse(entities_xml)
	root = tree.getroot()

	# 遍历子元素
	for child in root:
		print(f"标签: {child.tag}, 属性: {child.attrib}")
	# 查找特定元素
	# for item in root.findall('item'):
	# 	name = item.find('name').text
	# 	print(name)

	# 使用 XPath
	# elements = root.findall(".//name")  # 查找所有 name 标签

def CopyKBECodeToCodeTemplate():
	rst = ""
	export_path = "code.txt"
	fix_code_path = "fixcode.txt"
	with open(fix_code_path, "r", encoding="utf-8") as f:
		rst = f.read()

	if os.path.isfile(export_path):
		os.remove(export_path)
	for name in os.listdir(copy_dir):
		full_path = os.path.join(copy_dir, name)
		if os.path.isfile(full_path):  # 文件
			if name.endswith(".gd") and name not in m_IgnoreLst:
				_code = ""
				with open(full_path, "r", encoding="utf-8") as f:
					_code = f.read()
				cls_name = name.replace(".gd", "")
				print(cls_name)
				rst += m_CopyCodeTemplateStr.format(cls_name, '\"\"\"' + _code + '\"\"\"') + "\n"

	with open(export_path, "w", encoding="utf-8") as _f:
		_f.write(rst)
		print(rst)

def ExportSDKCode():
	ParseEntitiesXml(entities_xml)
	for name in os.listdir(entity_defs):
		full_path = os.path.join(entity_defs, name)
		if os.path.isfile(full_path):  # 文件
			if name.endswith(".def"):
				entity_name = name.replace(".def", "")
				m_Entities[entity_name] = EntityParse(entity_name, full_path)
			elif name == "types.xml":
				pass
		elif os.path.isdir(full_path):  # 文件夹
			print(f"文件夹: {name}")

	shutil.rmtree(export_dir, ignore_errors=True)
	os.makedirs(export_dir, exist_ok=True)
	os.makedirs(export_dir+"Components", exist_ok=True)
	os.makedirs(export_dir+"Entities", exist_ok=True)

	codes = [x for x in dir(CodeTemplate) if not x.startswith('_')]
	for code in codes:
		codeTemp = getattr(CodeTemplate, code)
		if isinstance(codeTemp, type) and issubclass(codeTemp, CodeTemplate.CodeTemplate) and codeTemp != CodeTemplate.CodeTemplate:
			codeObj = codeTemp()
			file_path = os.path.join(export_dir, codeObj.m_Path)
			print("写入：" + codeObj.m_Path)
			with open(file_path, "w", encoding="utf-8") as f:
				f.write(codeObj.GetCode())

# 按装订区域中的绿色按钮以运行脚本。
if __name__ == '__main__':
	pass
	ExportSDKCode()
	#CopyKBECodeToCodeTemplate()



