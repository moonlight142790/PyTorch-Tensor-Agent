import json
import re

def handler(params):
    try:
        raw_llm_str = params.get('llm_result', '')
        
        # 获取关卡数，兜底值为1
        round_val_str = params.get('round_val', '1')
        current_r = 1 if not round_val_str or str(round_val_str).strip() in ['', '0'] else int(round_val_str)
        current_phase = params.get('phase_val', 'init')
        kb_text = str(params.get('kb_result', '')).strip() 
        
        # --- 1. 基础清洗 (使用动态拼接绕过画布截断Bug) ---
        cleaned_str = raw_llm_str.strip()
        if cleaned_str.startswith('`'*3 + 'json'): 
            cleaned_str = cleaned_str[7:]
        elif cleaned_str.startswith('`'*3): 
            cleaned_str = cleaned_str[3:]
        if cleaned_str.endswith('`'*3): 
            cleaned_str = cleaned_str[:-3]
        cleaned_str = cleaned_str.strip()
        
        # --- 2. 字段分离解析 ---
        try:
            data = json.loads(cleaned_str)
            message = data.get("message", "")
            code_snippet = data.get("code", "")
            is_c_raw = data.get("is_correct", False)
            is_correct = str(is_c_raw).lower() == 'true'
            is_f_raw = data.get("is_finished", False)
            is_finished = str(is_f_raw).lower() == 'true'
        except Exception:
            msg_match = re.search(r'"message"\s*:\s*"(.*?)"\s*(?:,\s*"code"|,\s*"is_correct"|,\s*"is_finished"|})', cleaned_str, re.DOTALL)
            code_match = re.search(r'"code"\s*:\s*"(.*?)"\s*(?:,\s*"message"|,\s*"is_correct"|,\s*"is_finished"|})', cleaned_str, re.DOTALL)
            is_corr_match = re.search(r'"is_correct"\s*:\s*"?\s*(true|false)\s*"?', cleaned_str, re.IGNORECASE)
            is_fin_match = re.search(r'"is_finished"\s*:\s*"?\s*(true|false)\s*"?', cleaned_str, re.IGNORECASE)
            
            message = msg_match.group(1).replace('\\"', '"').replace('\\n', '\n') if msg_match else ""
            code_snippet = code_match.group(1).replace('\\"', '"').replace('\\n', '\n') if code_match else ""
            is_correct = is_corr_match.group(1).lower() == 'true' if is_corr_match else False
            is_finished = is_fin_match.group(1).lower() == 'true' if is_fin_match else False

        # --- 3. 超级代码外挂 (使用正则数量词绕过截断) ---
        if not code_snippet and '`'*3 in message:
            hidden_code = re.search(r'`{3}(?:python)?\s*(.*?)\s*`{3}', message, re.DOTALL | re.IGNORECASE)
            if hidden_code:
                code_snippet = hidden_code.group(1).strip()
                message = re.sub(r'`{3}(?:python)?.*?`{3}', '', message, flags=re.DOTALL | re.IGNORECASE).strip()
        
        if not code_snippet and '`'*3 in raw_llm_str:
            hidden_code = re.search(r'`{3}(?:python)?\s*(.*?)\s*`{3}', raw_llm_str, re.DOTALL | re.IGNORECASE)
            if hidden_code:
                code_snippet = hidden_code.group(1).strip()

        # --- 4. 物理外挂：智能语义纠错 ---
        if not is_correct and message:
            success_keywords = ['恭喜', '太棒了', '非常棒', '挑战成功', '正确', '完美']
            if any(kw in message for kw in success_keywords):
                is_correct = True

        # --- 5. 安全组装 ---
        reply_text = message.strip()
        if code_snippet and len(code_snippet.strip()) > 0:
            formatted_code = code_snippet.strip()
            formatted_code = formatted_code.replace('; ', '\n').replace(';', '\n')
            formatted_code = formatted_code.replace('\\n', '\n')
            formatted_code = formatted_code.replace('`'*3+'python', '').replace('`'*3, '').strip()
            
            # 动态拼接 Markdown 代码块外壳
            reply_text += "\n\n" + "`"*3 + "python\n" + formatted_code + "\n" + "`"*3

        # --- 6. 终极熔断防线 ---
        MAX_ROUND_INDEX = 12 
        if kb_text:
            levels = re.findall(r'【关卡(\d+)】', kb_text)
            if levels:
                MAX_ROUND_INDEX = max([int(l) for l in levels])
                
        if current_phase == "challenge" and is_correct and current_r >= MAX_ROUND_INDEX:
            is_finished = True

        if not kb_text or len(kb_text) < 10:
            is_finished = True

        # --- 7. 状态流转 ---
        new_phase = current_phase
        new_round = current_r

        if is_finished:
            reply_text = "【🎉大满贯！】恭喜你完美通关所有张量实操挑战！从基础属性到高级操作你都已完全掌握！"
            new_round = 1  
            new_phase = "end" 
            knowledge_point = "全部通关"
        else:
            if current_phase == "init":
                new_phase = "demo"
            elif current_phase == "demo":
                if is_correct:
                    new_phase = "challenge"
            elif current_phase == "challenge":
                if is_correct:
                    new_round += 1
                    new_phase = "demo"

            # 绝对精准匹配标题
            title_match = re.search(r'【关卡' + str(new_round) + r'】(.*?)\n', kb_text + '\n')
            if title_match:
                knowledge_point = f"【关卡{new_round}】{title_match.group(1).strip()}"
            else:
                knowledge_point = f"正在学习新关卡..."

        status_line = f"【系统 Debug: 当前第 {new_round} 关 | 阶段: {new_phase} | 判卷: {'通过✅' if is_correct else '等待或报错❌'} | 知识点: {knowledge_point}】"
        
        return {
            "new_round": str(new_round),
            "new_phase": new_phase,
            "reply": f"{status_line}\n\n{reply_text}"
        }
        
    except Exception as e:
        return {
            "new_round": str(params.get('round_val', '1')),
            "new_phase": params.get('phase_val', 'init'),
            "reply": f"解析异常: {str(e)}\n\n原始输出:\n{params.get('llm_result', '')}"
        }