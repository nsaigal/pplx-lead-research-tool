#!/usr/bin/env python3
"""
Simple Lead Research System
Researches leads for AI and malnutrition initiatives
"""

import csv
import time
import os
import json
from datetime import datetime
from sonar_api import PerplexitySonarAPI

# Cost per million tokens for each model
MODEL_COSTS = {
    "sonar": {"prompt": 1, "completion": 1},
    "sonar-pro": {"prompt": 3, "completion": 15},
    "sonar-reasoning": {"prompt": 1, "completion": 5},
    "sonar-reasoning-pro": {"prompt": 2, "completion": 8},
    "sonar-deep-research": {"prompt": 2, "completion": 8, "citation": 2, "search": 5, "reasoning": 3}
}

def calculate_cost(usage, model):
    """Calculate the cost of the usage"""
    if model not in MODEL_COSTS:
        return 0
    
    costs = MODEL_COSTS[model]
    cost = (usage.get('prompt_tokens', 0) / 1_000_000 * costs['prompt'] + 
            usage.get('completion_tokens', 0) / 1_000_000 * costs['completion'])
    
    if model == "sonar-deep-research":
        cost += (usage.get('citation_tokens', 0) / 1_000_000 * costs['citation'] +
                usage.get('num_search_queries', 0) / 1_000 * costs['search'] +
                usage.get('reasoning_tokens', 0) / 1_000_000 * costs['reasoning'])
    
    return cost

def standardize_usage(usage):
    """Standardize usage data structure"""
    return {
        "prompt_tokens": usage.get('prompt_tokens', 0),
        "completion_tokens": usage.get('completion_tokens', 0),
        "total_tokens": usage.get('total_tokens', 0),
        "search_context_size": usage.get('search_context_size', ""),
        "citation_tokens": usage.get('citation_tokens', 0),
        "num_search_queries": usage.get('num_search_queries', 0),
        "reasoning_tokens": usage.get('reasoning_tokens', 0)
    }

def create_lead_folder():
    """Create the leads folder if it doesn't exist"""
    if not os.path.exists('leads'):
        os.makedirs('leads')
        print("📁 Created 'leads' folder")

def sanitize_filename(name):
    """Convert name to safe filename"""
    safe_name = "".join(c for c in name if c.isalnum() or c in (' ', '-', '_')).rstrip()
    return safe_name.replace(' ', '_')

def save_lead_md(lead_data):
    """Save lead research to individual markdown file"""
    filename = sanitize_filename(lead_data['name'])
    filepath = f"leads/{filename}.md"
    
    with open(filepath, 'w', encoding='utf-8') as file:
        file.write(f"# {lead_data['name']}\n\n")
        file.write(f"**Title:** {lead_data['title']}\n")
        file.write(f"**Facility:** {lead_data['facility']}\n")
        file.write(f"**Location:** {lead_data['location']}\n")
        file.write(f"**Research Date:** {lead_data['timestamp']}\n\n")
        
        file.write(lead_data['context'])
        file.write("\n\n")

        if lead_data['outreach_message']:
            file.write(f"## Outreach Message\n\n> {lead_data['outreach_message']}\n\n")
        
        file.write("## Citations\n\n")
        if lead_data['citations']:
            for i, citation in enumerate(lead_data['citations'], 1):
                file.write(f"{i}. {citation}\n")
        else:
            file.write("No citations found.\n")
    
    print(f"💾 Saved: {filepath}")

def extract_content_from_response(response, model):
    """Extract and format content from API response"""
    if not response or 'choices' not in response:
        return "No relevant information found", []
    
    content = response['choices'][0]['message']['content']
    if not content or len(content.strip()) <= 50:
        return "No relevant information found", []
    
    try:
        json_data = json.loads(content)
        context_parts = []
        
        if json_data.get('quick_bio'):
            context_parts.append(f"## Quick Bio\n{json_data['quick_bio']}")
        if json_data.get('lead_signal'):
            context_parts.append(f"## Lead Signal\n{json_data['lead_signal']}")
        if json_data.get('relevant_experience'):
            context_parts.append(f"## Relevant AI/Nutrition/Health Tech Experience\n{json_data['relevant_experience']}")
        
        return "\n\n".join(context_parts) + "\n\n", []
    except json.JSONDecodeError:
        return f"Error parsing response: {content}", []

def collect_citations(response):
    """Collect citations from API response"""
    citations = []
    
    if 'citations' in response and response['citations']:
        citations.extend(response['citations'])
    
    if 'search_results' in response and response['search_results']:
        for result in response['search_results']:
            if result.get('title') and result.get('url'):
                citations.append(f"{result['title']} - {result['url']}")
    
    return list(set(citations))  # Remove duplicates

def research_lead(api, name, title, facility, location):
    """Research a single lead for AI and malnutrition initiatives"""
    print(f"\n🔍 Researching: {name} - {title} at {facility}")
    
    query = f'"Individual: {name}" {title} {facility} {location}'
    model = "sonar-pro"
    
    print(f"  Query: {query}")
    print(f"  Model: {model}")
        
    try:
        response = api.research_lead(query, model=model, search_focus="web", search_recency_filter="year")
        
        context, _ = extract_content_from_response(response, model)
        citations = collect_citations(response)
        
        if response and 'usage' in response:
            usage = standardize_usage(response['usage'])
            print(f"    Usage: {usage}")
            cost = calculate_cost(usage, model)
            print(f"    Cost: ${cost:.4f}")
        
    except Exception as e:
        print(f"    Error: {e}")
        context = "Error during research"
        citations = []
    
    return {
        'name': name,
        'title': title,
        'facility': facility,
        'location': location,
        'context': context,
        'citations': citations,
        'timestamp': datetime.now().isoformat()
    }

def generate_outreach_message(api, lead_data):
    """Generate an outreach message for the lead"""
    print(f"  🤖 Generating outreach message for {lead_data['name']}...")

    model = "sonar"
    
    try:
        response = api.generate_outreach_message(model, json.dumps(lead_data, indent=2))
        
        if response and 'usage' in response:
            usage = standardize_usage(response['usage'])
            print(f"    Usage: {usage}")
            cost = calculate_cost(usage, model)
            print(f"    Cost: ${cost:.4f}")
        
        if response and 'choices' in response:
            print(f"  ✅ Outreach message generated successfully")
            return response['choices'][0]['message']['content']
        else:
            print(f"  ⚠️  No outreach message generated")
            return "No outreach message generated"
            
    except Exception as e:
        print(f"  ❌ Error generating outreach message: {e}")
        return "Error generating outreach message"

def is_already_researched(name):
    """Check if a lead has already been researched"""
    filename = sanitize_filename(name)
    return os.path.exists(f"leads/{filename}.md")

def create_index_file(results):
    """Create an index file listing all researched leads"""
    index_path = "leads/README.md"
    
    with open(index_path, 'w', encoding='utf-8') as file:
        file.write("# Lead Research Index\n\n")
        file.write(f"Total leads researched: {len(results)}\n")
        file.write(f"Research completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        file.write("## Leads\n\n")
        for result in results:
            filename = sanitize_filename(result['name'])
            file.write(f"- [{result['name']}]({filename}.md) - {result['facility']}\n")
        
        leads_with_info = sum(1 for r in results if r['context'] != "No relevant information found")
        file.write(f"\n## Summary\n\n")
        file.write(f"- Leads with findings: {leads_with_info}\n")
        file.write(f"- Leads with no findings: {len(results) - leads_with_info}\n")
    
    print(f"📋 Created index file: {index_path}")

def main(csv_path='leads.csv', prompts_path='prompts.yaml'):
    """Main function to run the research"""
    print("🚀 LEAD RESEARCH SYSTEM")
    print("=" * 50)
    
    if not os.getenv('PERPLEXITY_API_KEY'):
        print("❌ Error: Set PERPLEXITY_API_KEY environment variable")
        print("Example: export PERPLEXITY_API_KEY=your_key_here")
        return
    
    try:
        create_lead_folder()
        api = PerplexitySonarAPI(prompts_path=prompts_path)
        
        # Read CSV
        with open(csv_path, 'r', encoding='utf-8') as file:
            rows = list(csv.DictReader(file))
        
        print(f"Found {len(rows)} leads to research")
        results = []
        
        # Research each lead
        for i, row in enumerate(rows, 1):
            print(f"\n{'='*60}")
            print(f"Lead {i}/{len(rows)}")
            
            if is_already_researched(row['Name']):
                print(f"✅ Already researched: {row['Name']}")
                continue
            
            # Research lead
            result = research_lead(
                api, row['Name'], row['Title'], row['Facility'], row['Location']
            )
            
            # Generate outreach message
            print('Generating outreach message...')
            result['outreach_message'] = generate_outreach_message(api, result)
            
            results.append(result)
            save_lead_md(result)
            print(f"✅ Completed: {row['Name']}")
            
            # Wait between leads (except for the last one)
            if i < len(rows):
                print("⏳ Waiting 3 seconds...")
                time.sleep(3)
        
        print(f"\n🎉 Research completed for all {len(rows)} leads!")
        print("Results saved to individual .md files in the 'leads' folder")
        
        # Show summary and create index
        leads_with_info = sum(1 for r in results if r['context'] != "No relevant information found")
        print(f"Leads with findings: {leads_with_info}")
        create_index_file(results)
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    import argparse
    
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Research leads and generate outreach messages')
    parser.add_argument('--csv', default='leads.csv', 
                       help='Path to CSV file containing leads (default: leads.csv)')
    parser.add_argument('--prompts', default='prompts.yaml',
                       help='Path to prompts YAML file (default: prompts.yaml)')
    
    args = parser.parse_args()
    csv_path = args.csv
    prompts_path = args.prompts
    main(csv_path, prompts_path)