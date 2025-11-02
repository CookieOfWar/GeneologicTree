import random
import json
from pyvis.network import Network


SURNAMES = ['Иванов', 'Петров', 'Сидоров', 'Васильев', 'Кузнецов', 'Орлов', 'Семенов', 'Николаев', 'Громов', 'Трофимов']
NAMES = ['Иван', 'Петр', 'Сергей', 'Алексей', 'Михаил', 'Денис', 'Егор', 'Андрей', 'Игорь', 'Антон']
PATRONYMICS = ['Иванович', 'Петрович', 'Сергеевич', 'Алексеевич', 'Михайлович', 'Денисович', 'Егорович', 'Андреевич', 'Игоревич', 'Антонович']
RELATION_TYPES = ['супруг', 'ребёнок', 'родитель']

def random_fio():
  return f"{random.choice(SURNAMES)} {random.choice(NAMES)} {random.choice(PATRONYMICS)}"

def generate_family_data(num_people: int) -> list:
  people = [random_fio() for _ in range(num_people)]
  parents = {}
  children = {}
  spouses = set()
  relations = []
  for i in range(0, num_people - 2, 3):
    parent1, parent2, child = people[i], people[i+1], people[i+2]
    if child in (parent1, parent2):
      continue
    parents.setdefault(child, set()).update([parent1, parent2])
    children.setdefault(parent1, set()).add(child)
    children.setdefault(parent2, set()).add(child)
    relations.extend([
      f"{parent1} родитель {child}",
      f"{parent2} родитель {child}",
      f"{child} ребёнок {parent1}",
      f"{child} ребёнок {parent2}"
    ])

  for i in range(0, num_people - 1, 2):
    person1, person2 = people[i], people[i+1]
    if (person2 in parents.get(person1, set()) or person1 in parents.get(person2, set()) or
      person2 in children.get(person1, set()) or person1 in children.get(person2, set())):
      continue
    if (person1, person2) in spouses or (person2, person1) in spouses:
      continue
    if person1 == person2:
      continue
    spouses.add((person1, person2))
    spouses.add((person2, person1))
    relations.append(f"{person1} супруг {person2}")
    relations.append(f"{person2} супруг {person1}")
  return relations

def write_random_family_data(filename: str, num_people: int):
  data = generate_family_data(num_people)
  with open(filename, 'w', encoding='utf-8') as f:
    for line in data:
      f.write(line + '\n')


class FamilyGraph:
  def __init__(self):
    self.people = set()
    self.relationships = []

  def add_relationship(self, person1: str, relation: str, person2: str):
    self.people.add(person1)
    self.people.add(person2)
    self.relationships.append((person1, relation, person2))

  def to_dict(self):
    return {
      'people': list(self.people),
      'relationships': [
        {'from': r[0], 'relation': r[1], 'to': r[2]}
        for r in self.relationships
      ]
    }

def read_family_data(filename: str) -> FamilyGraph:
  graph = FamilyGraph()
  with open(filename, 'r', encoding='utf-8') as f:
    for line in f:
      line = line.strip()
      if not line:
        continue
      parts = line.split()
      if len(parts) < 7:
        continue
      person1 = ' '.join(parts[0:3])
      relation = parts[3]
      person2 = ' '.join(parts[4:7])
      if relation not in RELATION_TYPES:
        continue
      graph.add_relationship(person1, relation, person2)
  return graph

def write_family_json(filename: str, graph: FamilyGraph):
  with open(filename, 'w', encoding='utf-8') as f:
    json.dump(graph.to_dict(), f, ensure_ascii=False, indent=2)


def visualize_family_graph_pyvis(graph: FamilyGraph, out_html: str = "genealogy.html"):
  net = Network(height="900px", width="100%", directed=True, notebook=False)
  net.force_atlas_2based()
  for person in graph.people:
    net.add_node(person, label=person, title=person)
  for person1, relation, person2 in graph.relationships:
    color = {'супруг': 'blue', 'родитель': 'green', 'ребёнок': 'orange'}.get(relation, 'gray')
    net.add_edge(person1, person2, label=relation, color=color, arrows='to')
  net.write_html(out_html)


if __name__ == '__main__':
  try:
    open('input_family.txt', 'r', encoding='utf-8').close()
  except FileNotFoundError:
    write_random_family_data('input_family.txt', 350)

  family_graph = read_family_data('input_family.txt')

  write_family_json('output_family.json', family_graph)

  visualize_family_graph_pyvis(family_graph, out_html="genealogy.html")

  print("Сгенерированы input_family.txt по требованию, output_family.json и genealogy.html")
  print("Откройте genealogy.html в браузере для просмотра генеалогического древа.")
