import os

base_dir = '/home/gawain/projects/data_value_inference/03_code/app/frontend/src'

# 1. Update types.ts
types_path = os.path.join(base_dir, 'types.ts')
with open(types_path, 'r', encoding='utf-8') as f:
    types_content = f.read()

types_content = types_content.replace('export interface DemoField {', 'export interface Field {')
types_content = types_content.replace('export interface DemoOpportunity {', 'export interface Opportunity {')

new_types = """
export interface Project {
  id: string
  name: string
  client: string
  industry: string
  deliveryMode: string
  stage: string
  owner: string
  role: string
}

export interface BusinessBrief {
  goal: string
  kpi: string
  process: string
  decisionFrequency: string
  costOfError: string
}
"""
types_content += new_types
with open(types_path, 'w', encoding='utf-8') as f:
    f.write(types_content)

# 2. Update api.ts
api_path = os.path.join(base_dir, 'services', 'api.ts')
with open(api_path, 'r', encoding='utf-8') as f:
    api_content = f.read()

# I will replace the end of api.ts to add new methods.
new_methods = """
  // Phase 2 mock methods for demo project
  async getProjectContext(projectId: string): Promise<any> {
    if (projectId === 'demo-project') {
      const demo = await import('../data/demoProject')
      return demo.demoProject
    }
    throw new Error('Not implemented for real projects yet')
  },
  async getFields(job: JobDetail | null): Promise<any[]> {
    const demo = await import('../data/demoProject')
    return demo.fieldsFromJob(job)
  },
  async getOpportunities(job: JobDetail | null): Promise<any[]> {
    const demo = await import('../data/demoProject')
    return demo.opportunitiesFromJob(job)
  }
}
"""
api_content = api_content.replace('  }\n}\n', '  },' + new_methods.lstrip())
with open(api_path, 'w', encoding='utf-8') as f:
    f.write(api_content)

# 3. Update all vue files to use Field and Opportunity
def replace_in_files(directory):
    for root, _, files in os.walk(directory):
        for file in files:
            if file.endswith('.vue') or file.endswith('.ts'):
                filepath = os.path.join(root, file)
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                new_content = content.replace('DemoField', 'Field').replace('DemoOpportunity', 'Opportunity')
                if new_content != content:
                    with open(filepath, 'w', encoding='utf-8') as f:
                        f.write(new_content)

replace_in_files(os.path.join(base_dir, 'pages'))
replace_in_files(os.path.join(base_dir, 'layouts'))
replace_in_files(os.path.join(base_dir, 'data'))

print("Phase 2 refactoring script executed successfully.")
