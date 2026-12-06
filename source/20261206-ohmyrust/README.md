# ohmyrust verification archive

Primary https://github.com/agnogad/ohmyrust @8eb89b3aae5e000929a833edf1868db6f6f077e1, MIT v0.1.0.30unmodifiedupstreamfiles and hash audit retained. No installintoactualuserglobals; projectcopyin ownedtemporaryfolderonly.

Reproduce: clone that revision to /tmp/ohmyrust-20261206, run npm test there (no npm installneeded). ActualNode26.10.0,Rust/Cargo1.98.1 macOSARM64:16pass1fail. Existingcargo-deny rejects originalgeneratedrune-guicratebecause licensefieldmissing; generatedfixture rechecked withfull cargo-denyoutput. Not claiminguniversaltestfailureifotheroptionaltoolsenvironment.

research/smoke.py executes7isolatedscenarios onoriginalCLIwithtemporaryfixtures. Controlledavailabilityscenario hidesdeny/machete/nextest only anddelegatesfmt/clippy/testtodirectcargo fromrustupwhichcargo, settingCARGOexplicittoavoid thismachine'smbxwrapper recursion. Preliminary harnesspath andwrappermistakes corrected;debuglogsretainedprivatejob,not presentedas upstreambugs.

Finalsmokeexpected outcomesincludeintendedfailures(singlelineunwrap,wrapperconflict,realcargo-deny); assertionspassed. Multilineunwrap isvalidRustwithcargo checkoffline, auditmisses; functionnotexecuted. The originalimplementationisunmodified. NoAIcodingeffectstudy, no cachetiming/migration/GUItests.

CovergeneratedlocallyFLUX12110,manual/machineverified;3LittleMbodyfigures. BlogandM2samefinalmarkdown. Semanticindexonce,public+remoteproofsseparate.
