---
layout: about
title: about
permalink: /
subtitle: Ph.D. student in Computer Science, University of Utah

profile:
  align: right
  image: prof_pic.jpg # placeholder; replace assets/img/prof_pic.jpg with your photo (same file name)
  image_circular: false # crops the image to make it circular
  more_info: >
    <ul>
    <li><i class="fa-solid fa-location-dot" aria-hidden="true"></i>Salt Lake City, UT</li>
    <li><i class="fa-solid fa-building-columns" aria-hidden="true"></i>University of Utah</li>
    <li><a href="https://github.com/OnemoreRain"><svg class="pi" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"/></svg>GitHub</a></li>
    <li><a href="https://scholar.google.com/citations?user=ies1q_YAAAAJ"><svg class="pi" viewBox="0 0 24 24" aria-hidden="true"><path d="M5.242 13.769L0 9.5 12 0l12 9.5-5.242 4.269C17.548 11.249 14.978 9.5 12 9.5c-2.977 0-5.548 1.748-6.758 4.269zM12 10a7 7 0 1 0 0 14 7 7 0 0 0 0-14z"/></svg>Google Scholar</a></li>
    </ul>

selected_papers: false # the publication list is written below, under the heading "publications"
social: true # includes social icons at the bottom of the page

announcements:
  enabled: false # includes a list of news items
  scrollable: true # adds a vertical scroll bar if there are more than 3 news items
  limit: 5 # leave blank to include all the news in the `_news` folder

latest_posts:
  enabled: false
  scrollable: true # adds a vertical scroll bar if there are more than 3 new posts items
  limit: 3 # leave blank to include all the blog posts
---

I am a Ph.D. student in Computer Science at the University of Utah, advised by Prof. Guanhong Tao in the SaLT Lab. I work on the security of large language models (LLMs) and the agents built on them. My recent papers study how misleading tool descriptions and malicious web pages can steer what an agent does, and test whether defenses hold up against attackers who know them. I also study jailbreak backdoors: hidden triggers that make a model answer harmful requests, even after safety alignment.

Outside the lab, I ski, ride motorcycles, and spend time outdoors.

## publications

<div class="publications">

{% bibliography --group_by none --query @*[selected=true]* %}

</div>
