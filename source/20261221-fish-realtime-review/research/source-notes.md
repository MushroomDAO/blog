# Fish Realtime curated first-party findings

Source: https://github.com/fishaudio/fish-realtime at 062d240559d4446204c5b88ef2ceecc5de17580b. Paper https://arxiv.org/abs/2612.21664 (Realtime1-Mini) and https://arxiv.org/abs/2612.21921 (ATD). Exact URL and paperID have no prior publication; precise name matches only newly ingested raw KB material. No old Blog/M2/draft; published list48001 cannot be queried.

README: Thinker35B-A3B with causal encoder is speech-input/text-or-tool-output; ATD4Bbackbone+0.6Bencoder every320ms with8states. HostedAPI uses Live3 speechlayer and160msdetector, while openreference combines320msATD/Thinker/S2Pro; hostedbenchmark doesnotestablishselfhostedreferenceperformance. 35Btotal not3Bmemory.

Repository benchmark summary: ArtificialAnalysisS2Sv2.1 index84.9 fifth/23; BBA99.7/tauVoice2.080.7 firstamongcomparedmajorlabflagships, not universalranking. ArenaTaskSuccess82.6 contextualweakness. EarliercheckpointB200persistentSGLangsessionTTFT77-85ms,notacousticlatency. ATDinternalH200640sessionsp9953.3ms,notfullagents. ATDPDFprecomputedlogmel,loopback,320msarrival,mixedage10minsoak;allfull2000chunkscap383sessions.10languagesEOTF185.3-92.8notallstatesaggregate.

RealtimeREADME actualreference: eager draftnotplay; resumeddiscards; turn_endplays; bargeinstopsandkeepsonlyheardhistory. OpenAI GARealtimeWebSocket compatible subset; clientcommit/textonly/callertranscript/oldbetaeventsnotimplemented. B200twogpulayout12callsauthorreport;ATDREADME10GB+0.7GB/call,notinternal640servingenginecapacity. No real CUDA/weights/inference/phone/audioquality/TTFT/concurrency benchmark will be run for this review. CPU tests use real server loopback and scripted stand-ins for all three models.

License FishAudioCommunityv1.1 covers repositoryandassociatedweights, notMIT/Apache. Research/noncommercialallowed; communitycommercial subjecttoaggregateannualrevenue<500000USD and otherterms; HostedService separatelylicensed with exceptions defined inIII(c). Restrictions on othermodeltraining and attribution. S2Pro weightsseparatelicense. Article summarizes repositoryterms as of pin,notlegalclearance.
