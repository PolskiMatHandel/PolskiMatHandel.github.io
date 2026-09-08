import json
import string
import sys
import xml.etree.ElementTree as ET

GEEKLIST_ID = 383629


def outputGeekList(jsonList):
  xmlRoot = ET.Element("geeklist")
  for jsonGeekListItem in jsonList:
    xmlItem = ET.SubElement(
        xmlRoot, "item", {
            "index": str(jsonGeekListItem["number"]),
            "id": str(jsonGeekListItem["itemId"]),
            "outofdate": "False",
        })
    ET.SubElement(xmlItem, "username").text = jsonGeekListItem["bggUser"]
    ET.SubElement(xmlItem, "objectid").text = str(jsonGeekListItem["gameId"])
    ET.SubElement(xmlItem, "objectname").text = jsonGeekListItem["name"]
    for jsonSubitem in jsonGeekListItem["subitems"]:
      xmlComment = ET.SubElement(xmlItem, "comment", {
          "outofdate": "False",
      })
      ET.SubElement(xmlComment, "username").text = jsonGeekListItem["bggUser"]
      xmlGame = ET.SubElement(xmlComment, "game")
      ET.SubElement(xmlGame, "objectid").text = str(jsonSubitem["gameId"])
      ET.SubElement(xmlGame, "objectname").text = jsonSubitem["name"]
      ET.SubElement(xmlGame, "linktext")
      ET.SubElement(xmlGame, "full")
  ET.indent(xmlRoot)
  xmlTree = ET.ElementTree(xmlRoot)
  xmlTree.write(f'Geek List {GEEKLIST_ID}.xml',
                encoding='unicode',
                xml_declaration=True)


def outputListaSkrocona(jsonList):
  with open("Lista skrocona.html", "w") as file:
    file.write("""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Strict//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-strict.dtd">
<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="pl" lang="pl">
  <head>
    <meta http-equiv="Content-Language" content="pl" />
    <meta http-equiv="Content-Type" content="text/html;charset=UTF-8" />
    <meta http-equiv="Content-Style-Type" content="text/css" />
    <title>Lista skrócona</title>
    <style type="text/css">
      body {
        font-family: Verdana, "Lucida Grande", Arial, sans-serif;
      }

      ol {
        list-style-type: none;
        margin: 0em;
        padding: 0em;
      }
    </style>
  </head>
  <body>
    <ol>
""")
    for index, jsonGeekListItem in enumerate(jsonList):
      file.write(
          f'\t\t\t<li><a href="https://www.boardgamegeek.com/geeklist/{GEEKLIST_ID}/item/{jsonGeekListItem["itemId"]}#item{jsonGeekListItem["itemId"]}">{index+1}.</a>&nbsp;<a href="https://www.boardgamegeek.com/{jsonGeekListItem["type"]}/{jsonGeekListItem["gameId"]}">{jsonGeekListItem["name"]}</a>'
      )
      for jsonSubitem in jsonGeekListItem["subitems"]:
        file.write(
            f'&nbsp;+&nbsp;<a href="https://www.boardgamegeek.com/{jsonSubitem["type"]}/{jsonSubitem["gameId"]}">{jsonSubitem["name"]}</a>'
        )
      file.write(
          f'&nbsp;(od&nbsp;<a href="https://www.boardgamegeek.com/user/{jsonGeekListItem["bggUser"]}">{jsonGeekListItem["bggUser"]}</a>)</li>\n'
      )
    file.write("""		</ol>
  </body>
</html>
""")


def outputGrupyNazwaneAlfabetycznie(jsonList):

  def makeName(s):
    for c in string.punctuation:
      s = s.replace(c, '')
    s = s.replace('–', '_')
    s = s.replace(' ', '_')
    return s.upper()

  def handleItem(groups, index, itemId, jsonItem):
    list = groups.pop(makeName(jsonItem["name"]), [])
    list.append({
        "index": index,
        "itemId": itemId,
    })
    groups[makeName(jsonItem["name"])] = list
    return groups

  groups = {}
  for index, jsonGeekListItem in enumerate(jsonList):
    groups = handleItem(groups, index, jsonGeekListItem["itemId"],
                        jsonGeekListItem)
    for jsonSubitem in jsonGeekListItem["subitems"]:
      groups = handleItem(groups, index, jsonGeekListItem["itemId"],
                          jsonSubitem)
  groups = dict(sorted(groups.items(), key=lambda x: x[0]))

  with open("Grupy nazwane - Alfabetycznie.html", "w") as file:
    file.write("""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Strict//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-strict.dtd">
<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="pl" lang="pl">
  <head>
    <meta http-equiv="Content-Language" content="pl" />
    <meta http-equiv="Content-Type" content="text/html;charset=UTF-8" />
    <meta http-equiv="Content-Style-Type" content="text/css" />
    <title>Lista skrócona</title>
    <style type="text/css">
      body {
        font-family: Verdana, "Lucida Grande", Arial, sans-serif;
      }

      ul {
        list-style-type: none;
        margin: 0em;
        padding: 0em;
      }
    </style>
  </head>
  <body>
    <ul>
""")
    for name, offers in groups.items():
      file.write(f'\t\t\t\t<li>(nick)&nbsp;%{name}&nbsp;:')
      for offer in offers:
        file.write(
            f'&nbsp;<a href="https://www.boardgamegeek.com/geeklist/{GEEKLIST_ID}/item/{offer["itemId"]}#item{offer["itemId"]}">{offer["index"] + 1}</a>'
        )
      file.write(f'</li>\n')
    file.write("""		</ul>
  </body>
</html>
""")


if __name__ == '__main__':
  with open('list.json', 'r') as file:
      jsonList = json.load(file)
  outputGeekList(jsonList)
  outputListaSkrocona(jsonList)
  outputGrupyNazwaneAlfabetycznie(jsonList)

