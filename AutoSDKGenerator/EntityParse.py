import xml.etree.ElementTree as ET

class EntityParse:

	Properties = []
	ClientMethods = []
	BaseMethods = []
	CellMethods = []
	Entity_name = ""

	def __init__(self, entity_name, EntityDef):
		self.Entity_name = entity_name
		tree = ET.parse(EntityDef)
		root = tree.getroot()

		# 遍历子元素
		for child in root:
			if child.tag == "Properties":
				for prop in child:
					self.Properties.append(prop.text)
			elif child.tag == "ClientMethods":
				for method in child:
					self.ClientMethods.append(method.text)
			elif child.tag == "BaseMethods":
				for method in child:
					self.BaseMethods.append(method.text)
			elif child.tag == "CellMethods":
				for method in child:
					self.CellMethods.append(method.text)
			else:
				print(f"标签: {child.tag}, 属性: {child.attrib}")