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

I am a Ph.D. student in Computer Science at the University of Utah, advised by Prof. Guanhong Tao in the SaLT Lab. I work on the security of large language models (LLMs) and the agents built on them.

Outside the lab, I am an advanced snowboarder and motorcycle racer.

## publications

<div class="publications">

{% bibliography --group_by none --query @*[selected=true]* %}

</div>
