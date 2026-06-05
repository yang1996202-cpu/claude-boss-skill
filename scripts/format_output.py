#!/usr/bin/env python3
"""
Format boss-cli raw output (YAML/JSON) into readable Markdown tables.
Reads from stdin, writes Markdown to stdout.
"""

import sys
import json

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False


def parse_yaml_fallback(text):
    """Naive YAML parser for simple boss-cli output structures."""
    data = {}
    current_list = None
    current_item = None
    indent_stack = []

    lines = text.strip().split('\n')
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.lstrip()
        if not stripped or stripped.startswith('#'):
            i += 1
            continue

        indent = len(line) - len(stripped)

        # Top-level key like "data:"
        if stripped.endswith(':') and not stripped.startswith('-'):
            key = stripped[:-1].strip()
            data[key] = {}
            current_list = None
            i += 1
            continue

        # List item like "- actionDateDesc: ''"
        if stripped.startswith('- '):
            if current_list is None:
                current_list = []
                # Attach to parent key
                for k in data:
                    if isinstance(data[k], dict) and 'jobList' not in data[k]:
                        data[k]['jobList'] = current_list
                    elif isinstance(data[k], list):
                        current_list = data[k]

            item_text = stripped[2:]
            if ':' in item_text:
                key, val = item_text.split(':', 1)
                current_item = {key.strip(): val.strip().strip("'")}
                current_list.append(current_item)
            else:
                current_item = {}
                current_list.append(current_item)
            i += 1
            continue

        # Nested key-value like "  jobName: Python开发"
        if ':' in stripped and current_item is not None:
            key, val = stripped.split(':', 1)
            current_item[key.strip()] = val.strip().strip("'")
            i += 1
            continue

        i += 1

    return data


def parse_input(text):
    """Parse stdin text into Python dict."""
    text = text.strip()
    if not text:
        return None

    # Try JSON first
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Try YAML if available
    if HAS_YAML:
        try:
            return yaml.safe_load(text)
        except Exception:
            pass

    # Fallback naive parser
    return parse_yaml_fallback(text)


def extract_jobs(data):
    """Extract job list from various response shapes."""
    if not data:
        return []

    # Direct list
    if isinstance(data, list):
        return data

    # Common nested paths
    for key in ['jobList', 'jobs', 'list', 'data', 'cardList']:
        if key in data:
            val = data[key]
            if isinstance(val, list):
                return val
            elif isinstance(val, dict):
                for subkey in ['jobList', 'jobs', 'list', 'items', 'result', 'cardList']:
                    if subkey in val:
                        subval = val[subkey]
                        if isinstance(subval, list):
                            return subval

    # Deep search for job-like dicts
    def find_lists(obj, depth=0):
        if depth > 5:
            return []
        if isinstance(obj, list) and obj and isinstance(obj[0], dict):
            # Check if items look like job entries
            if any(k in obj[0] for k in ['jobName', 'positionName', 'brandName', 'salaryDesc', 'bossName']):
                return [obj]
            return []
        if isinstance(obj, dict):
            results = []
            for v in obj.values():
                results.extend(find_lists(v, depth + 1))
            return results
        return []

    lists = find_lists(data)
    return lists[0] if lists else []


def format_job(job, idx):
    """Extract display fields from a job dict."""
    # Job name
    name = job.get('jobName') or job.get('positionName') or job.get('name') or '未知职位'
    # Company
    company = job.get('brandName') or job.get('companyName') or job.get('brand') or '未知公司'
    # Salary
    salary = job.get('salaryDesc') or job.get('salary') or job.get('compensation') or '-'
    # Location
    location_parts = []
    for key in ['cityName', 'areaDistrict', 'businessDistrict']:
        if key in job and job[key]:
            location_parts.append(str(job[key]))
    location = ' '.join(location_parts) or '-'
    # Experience
    exp = job.get('jobExperience') or job.get('experience') or job.get('exp') or '-'
    # Degree
    degree = job.get('jobDegree') or job.get('degree') or job.get('degreeCategory') or '-'
    # Boss name
    boss = job.get('bossName') or job.get('recruiterName') or '-'
    # Scale / Stage
    scale = job.get('brandScaleName') or job.get('scaleName') or ''
    stage = job.get('brandStageName') or job.get('stageName') or ''
    company_info = ' '.join(filter(None, [scale, stage])) or '-'
    # Time (for applied jobs)
    time_desc = job.get('actionDateDesc') or '-'

    return {
        'idx': idx,
        'name': name,
        'company': company,
        'salary': salary,
        'location': location,
        'exp': exp,
        'degree': degree,
        'boss': boss,
        'company_info': company_info,
        'time': time_desc,
    }


def render_table(jobs):
    """Render jobs as Markdown table."""
    if not jobs:
        print("未找到职位数据。")
        return

    # Check if any job has time info (e.g., applied jobs)
    has_time = any(j.get('actionDateDesc') for j in jobs)

    # Header
    if has_time:
        print(f"| # | 时间 | 职位 | 公司 | 薪资 | 地点 | 经验 | 学历 |")
        print(f"|---|---|---|---|---|---|---|---|")
    else:
        print(f"| # | 职位 | 公司 | 薪资 | 地点 | 经验 | 学历 |")
        print(f"|---|---|---|---|---|---|---|")

    for i, job in enumerate(jobs, 1):
        row = format_job(job, i)
        # Escape pipe chars in content
        name = str(row['name']).replace('|', '\\|')
        company = str(row['company']).replace('|', '\\|')
        salary = str(row['salary']).replace('|', '\\|')
        location = str(row['location']).replace('|', '\\|')
        exp = str(row['exp']).replace('|', '\\|')
        degree = str(row['degree']).replace('|', '\\|')
        if has_time:
            time_col = str(row.get('time', '-')).replace('|', '\\|')
            print(f"| {row['idx']} | {time_col} | {name} | {company} | {salary} | {location} | {exp} | {degree} |")
        else:
            print(f"| {row['idx']} | {name} | {company} | {salary} | {location} | {exp} | {degree} |")


def render_chat_list(data):
    """Render chat/boss list."""
    if isinstance(data, list):
        items = data
    elif isinstance(data, dict):
        items = data.get('data', {}).get('list', []) if 'data' in data else []
        if not items:
            items = data.get('list', [])
    else:
        items = []

    if not items:
        print("暂无沟通记录。")
        return

    print(f"| # | Boss | 职位 | 公司 | 最新动态 |")
    print(f"|---|---|---|---|---|")
    for i, item in enumerate(items, 1):
        boss = item.get('bossName', '-') or item.get('name', '-')
        job = item.get('jobName', '-') or item.get('positionName', '-')
        company = item.get('brandName', '-') or item.get('companyName', '-')
        last = item.get('lastMessage', '') or item.get('lastMsg', '') or '-'
        print(f"| {i} | {boss} | {job} | {company} | {last[:30]}... |")


def render_interviews(data):
    """Render interview list."""
    if isinstance(data, list):
        items = data
    elif isinstance(data, dict):
        items = data.get('data', {}).get('list', []) if 'data' in data else []
        if not items:
            items = data.get('list', [])
    else:
        items = []

    if not items:
        print("暂无面试邀请。")
        return

    print(f"| # | 公司 | 职位 | 时间 | 地点 | 状态 |")
    print(f"|---|---|---|---|---|---|")
    for i, item in enumerate(items, 1):
        company = item.get('brandName', '-') or item.get('companyName', '-')
        job = item.get('jobName', '-') or item.get('positionName', '-')
        time = item.get('interviewTime', '') or item.get('time', '') or '-'
        location = item.get('address', '') or item.get('location', '') or '-'
        status = item.get('statusDesc', '') or item.get('status', '') or '-'
        print(f"| {i} | {company} | {job} | {time} | {location} | {status} |")


def render_profile(data):
    """Render user profile (me command)."""
    if not isinstance(data, dict):
        return

    d = data.get('data', data)
    print(f"**姓名**: {d.get('name', '-')}  ")
    print(f"**昵称**: {d.get('nickName', '-')}  ")
    print(f"**年龄**: {d.get('age', '-')}  ")
    print(f"**学历**: {d.get('degreeCategory', '-')}  ")
    print(f"**工作经验**: {d.get('workYearDesc', '-')}  ")
    print(f"**账号**: {d.get('account', '-')}  ")
    print(f"**简历状态**: {'已完善' if d.get('complete') else '待完善'}  ")


def main():
    text = sys.stdin.read()
    if not text.strip():
        print("(无输出)")
        return

    # If it's already formatted (batch-greet output), pass through
    if '🎯' in text or '┏' in text or '┃' in text:
        print(text)
        return

    data = parse_input(text)
    if data is None:
        # Not parseable, just print raw
        print(text)
        return

    # Detect content type
    text_lower = text.lower()

    # Handle empty API responses (e.g., empty chat, empty interviews)
    if isinstance(data, dict) and data.get('ok') is True:
        inner = data.get('data')
        if inner == {} or inner == []:
            # Only treat as empty if there are no content indicators
            content_indicators = ['joblist', 'cardlist', 'list', 'items']
            if not any(ind in text_lower for ind in content_indicators):
                print("暂无数据。")
                return

    # Profile (me command)
    if 'name' in text_lower and 'birthday' in text_lower and 'workyears' in text_lower:
        render_profile(data)
        return

    # Chat list
    if 'lastmessage' in text_lower or 'lastmsg' in text_lower:
        render_chat_list(data)
        return

    # Interview list
    if 'interviewtime' in text_lower or ('statusdesc' in text_lower and 'address' in text_lower):
        render_interviews(data)
        return

    # Default: job list
    jobs = extract_jobs(data)
    if jobs:
        render_table(jobs)
    else:
        # Fall back to pretty-print JSON
        print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
