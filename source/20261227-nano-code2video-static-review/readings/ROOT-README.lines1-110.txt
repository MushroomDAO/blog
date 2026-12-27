<p align="center">
  <picture><source
    media="(max-width: 515px), (min-width: 768px) and (max-width: 811px)" srcset="docs/assets/readme/hero/banner-compact-v3.svg"><source
    media="(max-width: 1119px)" srcset="docs/assets/readme/hero/banner-medium-v3.svg"><img
    src="docs/assets/readme/hero/banner-v3.svg" width="100%" align="top"
    alt="nanolize — Code with Agents. Code2Video turns a written brief into a film, from apollo_11.md to apollo_11.mp4. Start nano with nano-skill, or use nanolize to simplify an existing repository."></picture><a href="https://nvlabs.github.io/nanolize/"><picture><source
    media="(max-width: 515px), (min-width: 768px) and (max-width: 811px)" srcset="docs/assets/readme/hero/nav/project-small.svg" width="26.041%"><source
    media="(max-width: 1119px)" srcset="docs/assets/readme/hero/nav/project-medium.svg" width="29.814%"><img
    src="docs/assets/readme/hero/nav/project.svg" width="18.645%" align="top" alt="Project page"></picture></a><a href="https://nvlabs.github.io/nanolize/doc"><picture><source
    media="(max-width: 515px), (min-width: 768px) and (max-width: 811px)" srcset="docs/assets/readme/hero/nav/docs-small.svg" width="18.541%"><source
    media="(max-width: 1119px)" srcset="docs/assets/readme/hero/nav/docs-medium.svg" width="16.944%"><img
    src="docs/assets/readme/hero/nav/docs.svg" width="9.27%" align="top" alt="Documentation"></picture></a><a href="#quick-start"><picture><source
    media="(max-width: 515px), (min-width: 768px) and (max-width: 811px)" srcset="docs/assets/readme/hero/nav/start-small.svg" width="30.104%"><source
    media="(max-width: 1119px)" srcset="docs/assets/readme/hero/nav/start-medium.svg" width="24.537%"><img
    src="docs/assets/readme/hero/nav/start.svg" width="13.854%" align="top" alt="Quick start"></picture></a><a href="https://arxiv.org/abs/2612.10354"><picture><source
    media="(max-width: 515px), (min-width: 768px) and (max-width: 811px)" srcset="docs/assets/readme/hero/nav/report-small.svg" width="25.312%"><source
    media="(max-width: 1119px)" srcset="docs/assets/readme/hero/nav/report-medium.svg" width="28.703%"><img
    src="docs/assets/readme/hero/nav/report.svg" width="14.374%" align="top" alt="Technical report"></picture></a><a href="https://youtu.be/xcmsp6PqqwI"><picture><source
    media="(max-width: 515px), (min-width: 768px) and (max-width: 811px)" srcset="docs/assets/readme/hero/nav/video-small.svg" width="25.52%"><source
    media="(max-width: 1119px)" srcset="docs/assets/readme/hero/nav/video-medium.svg" width="28.611%"><img
    src="docs/assets/readme/hero/nav/video.svg" width="9.843%" align="top" alt="Watch the overview video on YouTube"></picture></a><a href="https://www.youtube.com/watch?v=M8on5zC0rvE"><picture><source
    media="(max-width: 515px), (min-width: 768px) and (max-width: 811px)" srcset="docs/assets/readme/hero/nav/tutorial-small.svg" width="25.729%"><source
    media="(max-width: 1119px)" srcset="docs/assets/readme/hero/nav/tutorial-medium.svg" width="27.592%"><img
    src="docs/assets/readme/hero/nav/tutorial.svg" width="11.25%" align="top" alt="Watch the tutorial on YouTube"></picture></a><a href="#-nano-code2video"><picture><source
    media="(max-width: 515px), (min-width: 768px) and (max-width: 811px)" srcset="docs/assets/readme/hero/nav/films-small.svg" width="48.75%"><source
    media="(max-width: 1119px)" srcset="docs/assets/readme/hero/nav/films-medium.svg" width="43.796%"><img
    src="docs/assets/readme/hero/nav/films.svg" width="22.76%" align="top" alt="Nano Code2Video films and source code"></picture></a><picture><source
    media="(max-width: 515px), (min-width: 768px) and (max-width: 811px)" srcset="docs/assets/readme/repository-tree-compact.svg"><source
    media="(max-width: 1119px)" srcset="docs/assets/readme/repository-tree-medium.svg"><img
    src="docs/assets/readme/repository-tree.svg" width="100%" align="top" alt="Repository tree. In nano-code2video/, harness/ coordinates agents, renders Blender scenes on a GPU cluster and checks the resulting film. skill/ contains rendering guides and capture tools. nanolize/ contains the Python core engine, CLI, MCP server and plugin workflows. nano-skill/SKILL.md contains the general coding rules."></picture>
</p>

## 🎬 Nano Code2Video<a name="nano-code2video"></a>

- [Nano Code2Video skill](nano-code2video/skill/) helps a single agent write code to build 3D scenes, animate cameras and sync sound.
- [nano code2video harness](nano-code2video/harness/) coordinates multiple agents to build Blender scenes, compare shots and render the film on a Slurm cluster.

<table>
  <thead>
    <tr>
      <th scope="col" align="left" width="245">Film</th>
      <th scope="col" align="left" width="85">Video</th>
      <th scope="col" align="left" width="85">Code</th>
      <th scope="col" align="left">Length</th>
      <th scope="col" align="left">Agents</th>
      <th scope="col" align="left">Tokens<br>(M)</th>
      <th scope="col" align="left">Model<br>cost</th>
      <th scope="col" align="left">GPU<br>hours</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th scope="row" align="left">Apollo 11 (<a href="https://nanolize.github.io/nano-apollo-11/">Blog</a>)</th>
      <td align="left"><a href="https://x.com/yukangchen_/status/2135771460216168536">X</a></td>
      <td align="left"><a href="https://github.com/NVlabs/nanolize/tree/code2video-apollo-11">Code</a></td>
      <td align="left">232s</td>
      <td align="left">14,271</td>
      <td align="left">23,381</td>
      <td align="left">$14,660.39</td>
      <td align="left">500.43</td>
    </tr>
    <tr>
      <th scope="row" align="left">Rally in the Rain (<a href="https://nanolize.github.io/nanolize-rally/">Blog</a>)</th>
      <td align="left"><a href="https://x.com/yukangchen_/status/2136144236978610311">X</a></td>
      <td align="left"><a href="https://github.com/NVlabs/nanolize/tree/code2video-rally">Code</a></td>
      <td align="left">40s</td>
      <td align="left">515</td>
      <td align="left">6,281</td>
      <td align="left">$4,518.60</td>
      <td align="left">731.30</td>
    </tr>
    <tr>
      <th scope="row" align="left">Space Elevator</th>
      <td align="left"><a href="https://x.com/yukangchen_/status/2135684721850163548">X</a></td>
      <td align="left"><a href="https://github.com/NVlabs/nanolize/tree/code2video-space-elevator">Code</a></td>
      <td align="left">28s</td>
      <td align="left">1,103</td>
      <td align="left">1,833</td>
      <td align="left">$1,211.43</td>
      <td align="left">39.44</td>
    </tr>
    <tr>
      <th scope="row" align="left">Nano Interstellar (<a href="https://nanolize.github.io/nano-interstellar/">Blog</a>)</th>
      <td align="left"><a href="https://x.com/yukangchen_/status/2135557197644095621">X</a></td>
      <td align="left"><a href="https://github.com/NVlabs/nanolize/tree/code2video-black-hole">Code</a></td>
      <td align="left">30s</td>
      <td align="left">761</td>
      <td align="left">1,039</td>
      <td align="left">$703.72</td>
      <td align="left">25.40</td>
    </tr>
    <tr>
      <th scope="row" align="left">The Last Bowl</th>
      <td align="left"><a href="https://x.com/yukangchen_/status/2135234778836381697">X</a></td>
      <td align="left"><a href="https://github.com/NVlabs/nanolize/tree/code2video-last-bowl">Code</a></td>
      <td align="left">30s</td>
      <td align="left">364</td>
      <td align="left">1,088</td>
      <td align="left">$691.30</td>
      <td align="left">41.18</td>
    </tr>
    <tr>
      <th scope="row" align="left">Relay Station</th>
      <td align="left"><a href="https://x.com/yukangchen_/status/2135055694537884013">X</a></td>
      <td align="left"><a href="https://github.com/NVlabs/nanolize/tree/code2video-relay-station">Code</a></td>
      <td align="left">15s</td>
      <td align="left">172</td>
      <td align="left">598</td>
      <td align="left">$376.60</td>
      <td align="left">22.81</td>
