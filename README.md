<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0a0f1e,50:0b3a4a,100:00e5ff&height=240&section=header&text=ANAS%20ABDELRAOUF&fontSize=58&fontColor=00e5ff&fontAlignY=36&desc=SOC%20Tier%201%20%7C%20Cybersecurity%20%7C%20Alexandria%2C%20Egypt&descSize=18&descColor=ffffff&descAlignY=58&animation=twinkling" width="100%" alt="Anas Abdelraouf header"/>

<a href="https://github.com/AnasAbdelraouf128">
  <img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=700&size=22&duration=3200&pause=900&color=00E5FF&background=0A0F1E&center=true&vCenter=true&width=860&height=64&lines=%3E_+SOC+Tier+1+%7C+CS+Student+%40+AUFS;Detect.+Investigate.+Respond.;Wazuh+%E2%86%92+MITRE+ATT%26CK+%E2%86%92+Local+LLM+%E2%86%92+Dashboard;Breaking+things+in+labs+to+catch+them+in+real+life." alt="typing banner"/>
</a>

<br/><br/>

![Status](https://img.shields.io/badge/STATUS-ON%20SHIFT-00e5ff?style=for-the-badge&labelColor=0a0f1e)
![Role](https://img.shields.io/badge/ROLE-SOC%20T1-00e5ff?style=for-the-badge&labelColor=0a0f1e)
![Threat](https://img.shields.io/badge/THREAT%20LEVEL-ELEVATED-ff2e4d?style=for-the-badge&labelColor=0a0f1e)
![Caffeine](https://img.shields.io/badge/CAFFEINE-CRITICAL-ffb300?style=for-the-badge&labelColor=0a0f1e)

<br/>

<img src="https://komarev.com/ghpvc/?username=AnasAbdelraouf128&label=THREAT+INTEL+VIEWS&color=00e5ff&style=for-the-badge&labelColor=0a0f1e" alt="profile views"/>

</div>

---

## `> whoami`

```console
anas@soc-01:~$ cat /etc/profile

  name        : Anas Abdelraouf
  role        : SOC T1  |  CS student @ AUFS
  org         : Code Veronic X
  location    : Alexandria, Egypt  (UTC+02:00)
  focus       : SIEM engineering, detection, offensive security
  languages   : English, Arabic (عربي)
  current_op  : SentinelView, a local-first, privacy-preserving AI SOC
  philosophy  : "Know the attack. Build the detection."

anas@soc-01:~$ status --verbose
  [OK] learning     [OK] shipping     [!!] sleep: not found
```

---

## `> active_operation` : SentinelView

> **A local-first, privacy-preserving AI SOC platform.**
> Telemetry never leaves your network. Triage runs on a self-hosted LLM, not a cloud API.

```mermaid
flowchart LR
    A[Endpoints & Logs] -->|telemetry| B[(Wazuh SIEM)]
    B -->|alerts| C{MITRE ATT&CK<br/>Heuristics}
    C -->|enriched context| D[[Local LLM<br/>Qwen 2.5]]
    D -->|triage + summary| E[React SOC Dashboard]
    E -->|analyst action| B

    style A fill:#0a0f1e,stroke:#00e5ff,color:#00e5ff
    style B fill:#0a0f1e,stroke:#00e5ff,color:#00e5ff
    style C fill:#0a0f1e,stroke:#ff2e4d,color:#ff2e4d
    style D fill:#0a0f1e,stroke:#ffb300,color:#ffb300
    style E fill:#0a0f1e,stroke:#00e5ff,color:#00e5ff
```

| Layer | Tech | Why |
|:--|:--|:--|
| **Detection** | Wazuh | Open-source SIEM/XDR backbone |
| **Mapping** | MITRE ATT&CK heuristics | Every alert tied to real adversary behavior |
| **Reasoning** | Qwen 2.5, self-hosted | AI triage with zero data exfiltration |
| **Interface** | React, custom dashboard | My lane: the analyst's cockpit, built from scratch |

---

## `> toolbox`

<div align="center">

![Wazuh](https://img.shields.io/badge/Wazuh-005571?style=for-the-badge&logoColor=white)
![MITRE](https://img.shields.io/badge/MITRE_ATT%26CK-ED1C24?style=for-the-badge&logoColor=white)
![SIEM](https://img.shields.io/badge/SIEM_Engineering-0a0f1e?style=for-the-badge&logoColor=00e5ff)
![IR](https://img.shields.io/badge/Incident_Response-0a0f1e?style=for-the-badge&logoColor=00e5ff)
![TryHackMe](https://img.shields.io/badge/TryHackMe-212C42?style=for-the-badge&logo=tryhackme&logoColor=white)

![Java](https://img.shields.io/badge/Java-ED8B00?style=for-the-badge&logo=openjdk&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![Node.js](https://img.shields.io/badge/Node.js-339933?style=for-the-badge&logo=nodedotjs&logoColor=white)
![Express](https://img.shields.io/badge/Express-000000?style=for-the-badge&logo=express&logoColor=white)

![Linux](https://img.shields.io/badge/Linux-FCC624?style=for-the-badge&logo=linux&logoColor=black)
![WSL](https://img.shields.io/badge/WSL2-0078D6?style=for-the-badge&logo=windows&logoColor=white)
![PowerShell](https://img.shields.io/badge/PowerShell-5391FE?style=for-the-badge&logo=powershell&logoColor=white)
![Git](https://img.shields.io/badge/Git-F05032?style=for-the-badge&logo=git&logoColor=white)

</div>

---

## `> featured_repos`

<div align="center">

<a href="https://github.com/AnasAbdelraouf128/Bank-System-Queue-System">
  <img src="https://github-readme-stats.vercel.app/api/pin/?username=AnasAbdelraouf128&repo=Bank-System-Queue-System&bg_color=0a0f1e&title_color=00e5ff&text_color=c9d1d9&icon_color=ff2e4d&border_color=00e5ff" alt="Bank-System-Queue-System" width="48%"/>
</a>
<a href="https://github.com/AnasAbdelraouf128/RegexToDFAConverter">
  <img src="https://github-readme-stats.vercel.app/api/pin/?username=AnasAbdelraouf128&repo=RegexToDFAConverter&bg_color=0a0f1e&title_color=00e5ff&text_color=c9d1d9&icon_color=ff2e4d&border_color=00e5ff" alt="RegexToDFAConverter" width="48%"/>
</a>
<a href="https://github.com/AnasAbdelraouf128/DEPI-Incident-response-project-">
  <img src="https://github-readme-stats.vercel.app/api/pin/?username=AnasAbdelraouf128&repo=DEPI-Incident-response-project-&bg_color=0a0f1e&title_color=00e5ff&text_color=c9d1d9&icon_color=ff2e4d&border_color=00e5ff" alt="DEPI Incident Response" width="48%"/>
</a>
<a href="https://github.com/AnasAbdelraouf128/Portfolio-">
  <img src="https://github-readme-stats.vercel.app/api/pin/?username=AnasAbdelraouf128&repo=Portfolio-&bg_color=0a0f1e&title_color=00e5ff&text_color=c9d1d9&icon_color=ff2e4d&border_color=00e5ff" alt="Portfolio" width="48%"/>
</a>

</div>

---

## `> ctf_log` : TryHackMe

```text
┌─────────────────────────────────────────────────────────────────┐
│  RECENT KILL CHAINS                                             │
├─────────────────────────────────────────────────────────────────┤
│  [✔] Forensics     DPAPI → Chrome creds → VeraCrypt → PDF stego │
│  [✔] AI Security   Prompt injection vs. an agentic AI target    │
│  [✔] Boot2Root     NoSQLi → EJS SSTI → RCE → privesc            │
│  [✔] Boot2Root     YAML deserialization → /proc cred extraction │
│  [✔] Web           OS cmd injection → internal API → root RCE   │
├─────────────────────────────────────────────────────────────────┤
│  NEXT: whatever breaks next.                                    │
└─────────────────────────────────────────────────────────────────┘
```

---

## `> live_telemetry`

<div align="center">

<img height="175" src="https://github-readme-stats.vercel.app/api?username=AnasAbdelraouf128&show_icons=true&hide_border=true&bg_color=0a0f1e&title_color=00e5ff&icon_color=ff2e4d&text_color=c9d1d9&ring_color=00e5ff&custom_title=Threat%20Intel%20Report&include_all_commits=true&count_private=true" alt="GitHub stats"/>
<img height="175" src="https://github-readme-stats.vercel.app/api/top-langs/?username=AnasAbdelraouf128&layout=compact&langs_count=6&hide_border=true&bg_color=0a0f1e&title_color=00e5ff&text_color=c9d1d9&custom_title=Attack%20Surface%20(Languages)" alt="Top languages"/>

<br/>

<img src="https://streak-stats.demolab.com/?user=AnasAbdelraouf128&hide_border=true&background=0A0F1E&ring=00E5FF&fire=FF2E4D&currStreakLabel=00E5FF&currStreakNum=FFFFFF&sideNums=FFFFFF&sideLabels=00E5FF&dates=8b949e" alt="Streak stats"/>

<br/>

<img src="https://github-readme-activity-graph.vercel.app/graph?username=AnasAbdelraouf128&bg_color=0a0f1e&color=00e5ff&line=ff2e4d&point=ffffff&area=true&area_color=00e5ff&hide_border=true&custom_title=Contribution%20Telemetry" alt="Activity graph" width="100%"/>

</div>

---

## `> kill_chain_snake`

<div align="center">
  <img src="https://raw.githubusercontent.com/AnasAbdelraouf128/AnasAbdelraouf128/output/github-snake-dark.svg" alt="Contribution snake"/>
</div>

---

## `> trophy_room`

<div align="center">
  <img src="https://github-profile-trophy.vercel.app/?username=AnasAbdelraouf128&theme=onedark&no-frame=true&column=7&margin-w=12&margin-h=12" alt="GitHub trophies"/>
</div>

---

## `> mission_principles`

```yaml
detect_first:     "You can't defend what you can't see."
attack_to_learn:  "Offense teaches detection better than any textbook."
local_first:      "Sensitive telemetry stays on your own hardware."
ship_it:          "A working dashboard beats a perfect diagram."
rotate_creds:     "If it's in a shared file, it's already compromised."
```

---

## `> establish_comms`

<div align="center">

[![LinkedIn](https://img.shields.io/badge/LinkedIn-0a0f1e?style=for-the-badge&logo=linkedin&logoColor=00e5ff)](https://www.linkedin.com/in/anas-abdelraouf-8a47a0371)
[![Gmail](https://img.shields.io/badge/Gmail-0a0f1e?style=for-the-badge&logo=gmail&logoColor=ff2e4d)](mailto:anasabdelraouf128@gmail.com)
[![Instagram](https://img.shields.io/badge/Instagram-0a0f1e?style=for-the-badge&logo=instagram&logoColor=00e5ff)](https://www.instagram.com/anas_abdelraouf)
[![X](https://img.shields.io/badge/X-0a0f1e?style=for-the-badge&logo=x&logoColor=00e5ff)](https://x.com/AnasWegz2004520)
[![Facebook](https://img.shields.io/badge/Facebook-0a0f1e?style=for-the-badge&logo=facebook&logoColor=00e5ff)](https://www.facebook.com/anas.abdelraouf.2025)
[![Repositories](https://img.shields.io/badge/Repositories-0a0f1e?style=for-the-badge&logo=github&logoColor=00e5ff)](https://github.com/AnasAbdelraouf128?tab=repositories)

<br/>

```text
 ┌──────────────────────────────────────────────┐
 │  "Every system is hackable.                  │
 │   The question is who finds it first."       │
 └──────────────────────────────────────────────┘
```

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:00e5ff,50:0b3a4a,100:0a0f1e&height=120&section=footer&animation=twinkling" width="100%" alt="footer"/>

<sub>All offensive techniques are practiced only in legal lab environments: CTFs, home labs, authorized targets.</sub>

</div>
