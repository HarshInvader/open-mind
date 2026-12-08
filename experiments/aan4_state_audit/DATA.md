# Data used by round 25 #3 (`experiments/aan4_state_audit/`)

- **Dataset:** Wiens, S. & Eklund, R. (2019). Open data: Effects of a Manual Response Requirement on Early and Late Correlates of Auditory Awareness. Stockholm University figshare. DOI 10.17045/sthlmuni.8281406.v1 ("AAN4").
- **Paper:** Eklund, R., Gerdfeldter, B. & Wiens, S. (2019). Frontiers in Psychology 10:2083. DOI 10.3389/fpsyg.2019.02083 (PMC6747040).
- **Licence:** CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/), read from the figshare API record `https://api.figshare.com/v2/articles/8281406` on 2026-12-08. Open access; no login, no paywall.
- **How:** `fetch.py`, run with `nice -n 20 .venv/bin/python -I`, 3 downloads at a time. Generic User-Agent (`Mozilla/5.0 (compatible; research-client)`), no cookies, no identifying headers.
- **Where:** `datasets/local/r25_aan4_eeg/` (new and empty before the fetch; ignored by git through `.gitignore` line 61, `datasets/local/`). Nothing there is redistributed by this repository. About 40 GB on disk (zips 16.7 GB, unpacked recordings 25.0 GB).
- **Handling:** untrusted data. Nothing in the data directory is executed, imported or sourced. The recordings are read only by MNE (`mne.io.read_raw_bdf`), the authors' ICA files only by `mne.preprocessing.read_ica`, the authors' scripts and lists only as text. All of our scripts live in `experiments/aan4_state_audit/`.
- **Behaviour logs:** not fetched again. `datasets/local/r25_aan4_logs/` from round 25 #1 is used (`experiments/aan4_miss_rt/DATA.md`).

## 1. Raw EEG: five zips (16,679,012,532 bytes)

Each zip's size and md5 were checked against the figshare record before it was kept (`out/fetch.log`), and again before unpacking (`out/unpack.log`).

| File | figshare file id | bytes | md5 (ours = figshare) | sha256 |
|---|---|---|---|---|
| `rawdata_2019_AAN4_01_to_10_bdf.zip` | 15499742 | 3,221,750,850 | 2f3147decc2a99b55b1b5ab4ac060316 | 5823a4c6e1f08b5a4d8902f08ed789722bb65d58e3c13356382b4920827cf38a |
| `rawdata_2019_AAN4_11_to_20_bdf.zip` | 15503639 | 3,110,272,576 | fcaf6ba2628187652db96a67db2613d3 | 8eeb7d6e961e0c1e70ca7d8a1c92445111742030487e83d97c4120a193666ac6 |
| `rawdata_2019_AAN4_21_to_30_bdf.zip` | 15503681 | 3,201,511,306 | 82a84375618f3507b2bb16d559ff0c95 | 0159094716935d36032301fd4d083f4dad087b40bcdff93208386b878e4da1b4 |
| `rawdata_2019_AAN4_31_to_40_bdf.zip` | 15504233 | 3,153,101,108 | e26205b9c0171a048bfeff09217404d2 | c1ef4e716364f37445a37b8f5644f8605adb548b216183d4306211edbfe91b85 |
| `rawdata_2019_AAN4_41_to_53_bdf.zip` | 15544403 | 3,992,376,692 | 8d9d4bdd37dd7e296b27a412124aceb1 | 08136e1f551b78cfb2bba18c9a564d36452ac316e6c2129ebfc3fb75a6d395bd |

- Download URL pattern: `https://ndownloader.figshare.com/files/<file id>`.
- The zips use Deflate64, which Python's `zipfile` cannot inflate. `fetch.py unpack` reads names, sizes and CRCs with `zipfile`, inflates each member named exactly `AAN4_fpNN.bdf` with the system `/usr/bin/unzip -j`, and checks its size and CRC-32 against the zip directory.
- **52 recordings** (BioSemi .bdf, 64 scalp channels + Nz + Cheek + 6 unused + Status, 1,024 Hz), subjects 1-49 and 51-53. Subject 50 is not in the zips; the last zip holds a 95-byte `fp50_excluded.txt`, which was listed and not written out.

### sha256 of the 52 unpacked recordings (`datasets/local/r25_aan4_eeg/bdf/`)

```
ffb9760c4252f01bc2e9046073ec08e8876b9cf166937d0546e17e20069d2130  AAN4_fp01.bdf  (485981696 bytes; from rawdata_2019_AAN4_01_to_10_bdf.zip)
52a1ed63d8c2a1df0cc1a735762815733c655b29a54bf11408990eb7efefa673  AAN4_fp02.bdf  (472750592 bytes; from rawdata_2019_AAN4_01_to_10_bdf.zip)
e4dddd9e4f9d487d27b471295dac116c969e3e1b3168b5bc458e09be339351fd  AAN4_fp03.bdf  (454137344 bytes; from rawdata_2019_AAN4_01_to_10_bdf.zip)
b4a2bae8477b9d44cd377f17715f202f1693f727287ce03a42dcc1c37eeed6d8  AAN4_fp04.bdf  (560658944 bytes; from rawdata_2019_AAN4_01_to_10_bdf.zip)
88616ccbf1848e1111a5a0a77310e85940a387b4c429220caf8b045dd305b6a9  AAN4_fp05.bdf  (471405056 bytes; from rawdata_2019_AAN4_01_to_10_bdf.zip)
ad2e6d6ed6175e8dc36dfa081c7dca76c05f79b4c27408f2ae36e9833208f3a4  AAN4_fp06.bdf  (518498816 bytes; from rawdata_2019_AAN4_01_to_10_bdf.zip)
0ebcabd63b815bf586b18b2866ac56649ce546af22b6a8369cc8aff68084447f  AAN4_fp07.bdf  (481720832 bytes; from rawdata_2019_AAN4_01_to_10_bdf.zip)
49d4dc21bb3591c27c6e4343e6cdba2047398d70f9e1736b07e25d11c50a7710  AAN4_fp08.bdf  (491363840 bytes; from rawdata_2019_AAN4_01_to_10_bdf.zip)
dffefab0725c02c1762e1abb00da0d53f67366c7afbc4f26397c30ab78ee15b4  AAN4_fp09.bdf  (467592704 bytes; from rawdata_2019_AAN4_01_to_10_bdf.zip)
3b074d164e7f34af8e1334a827a01ff926f203de15ba7b24a840033b99450c92  AAN4_fp10.bdf  (479926784 bytes; from rawdata_2019_AAN4_01_to_10_bdf.zip)
a7773bbb7b895a438d3670031a38269c5ac5e011f699fa597c2bc107fe19ce7a  AAN4_fp11.bdf  (491588096 bytes; from rawdata_2019_AAN4_11_to_20_bdf.zip)
86e0b6f127760852aa8e85162537d5116648f76ba3d0277eb65b85a8197b073e  AAN4_fp12.bdf  (462434816 bytes; from rawdata_2019_AAN4_11_to_20_bdf.zip)
3e420927a0c83a0d3bc2c10773944d963a7296f5445b736e28b08927f39452aa  AAN4_fp13.bdf  (479926784 bytes; from rawdata_2019_AAN4_11_to_20_bdf.zip)
df35b08446ac62c2240cea51186a41a9b92b7668bfdc5b3f3e885737c8adc3ee  AAN4_fp14.bdf  (466919936 bytes; from rawdata_2019_AAN4_11_to_20_bdf.zip)
b4cf046f7df4ac06cc5d9ef2f5c94e37db4401bd953d29161273585bb4b0a8c9  AAN4_fp15.bdf  (513565184 bytes; from rawdata_2019_AAN4_11_to_20_bdf.zip)
433e8ccf84369747f5e2a83b044033b4571c3d9b3ed2045a6357dddf17c769c4  AAN4_fp16.bdf  (448082432 bytes; from rawdata_2019_AAN4_11_to_20_bdf.zip)
e08cdbad114c521f6090c4640026d4fd5a14b21157e7f484a4c6589bacebc8c8  AAN4_fp17.bdf  (467816960 bytes; from rawdata_2019_AAN4_11_to_20_bdf.zip)
c5cc10af186b523fc844975ad0a0232923406f8815a4aff851f0b9df9be058b8  AAN4_fp18.bdf  (447409664 bytes; from rawdata_2019_AAN4_11_to_20_bdf.zip)
1a3aff25fc3a7af7113467ccc247e1179471756df4118349a698d528b54e0c22  AAN4_fp19.bdf  (458622464 bytes; from rawdata_2019_AAN4_11_to_20_bdf.zip)
413e5511beee15becd0e93867fbc9255fd59d0b00881b0453c614bd7235e4246  AAN4_fp20.bdf  (465798656 bytes; from rawdata_2019_AAN4_11_to_20_bdf.zip)
1691ba59a26147ed083bbd0281be385756faf737feeea39235fba498a9def0ed  AAN4_fp21.bdf  (510649856 bytes; from rawdata_2019_AAN4_21_to_30_bdf.zip)
a7ce49ea74000648744d955090f62a6e64b689d14473b544f8e51e198c324aba  AAN4_fp22.bdf  (470732288 bytes; from rawdata_2019_AAN4_21_to_30_bdf.zip)
987aafd584a0c102afb4aac23d9541cf35e7bde07ae7983129fd4ea720c871ed  AAN4_fp23.bdf  (450324992 bytes; from rawdata_2019_AAN4_21_to_30_bdf.zip)
ffe125af537809ae2ece0908622da96f86340dd5ae6a692fdee009bab5015e44  AAN4_fp24.bdf  (466247168 bytes; from rawdata_2019_AAN4_21_to_30_bdf.zip)
6bf170db4d9b3045081fd365d3e2eaa62cf7f26576938e3db82460c4a363a23a  AAN4_fp25.bdf  (462210560 bytes; from rawdata_2019_AAN4_21_to_30_bdf.zip)
95800a4f9064ffa1e536ee453f2e3bcc2bb54aa27e715e9dbe3bd529724c9645  AAN4_fp26.bdf  (497867264 bytes; from rawdata_2019_AAN4_21_to_30_bdf.zip)
aa4e28bd156b5fe1e0fc8384955beeb2badcfefa7e9b3db5bb6c9997cb65c14a  AAN4_fp27.bdf  (456379904 bytes; from rawdata_2019_AAN4_21_to_30_bdf.zip)
486abf28459a56f7832d4bcf6989f0b869b4b14148986916d6a58bd5e171f386  AAN4_fp28.bdf  (459070976 bytes; from rawdata_2019_AAN4_21_to_30_bdf.zip)
d52c93d7e482a75deaa65d6a7d2e463624c44c6a3e6c95ac560cf2d63fc2a59d  AAN4_fp29.bdf  (447858176 bytes; from rawdata_2019_AAN4_21_to_30_bdf.zip)
abf59e5a3e10acd960285365f62460ab5bc7b7bc177999c1e71e082160021b8b  AAN4_fp30.bdf  (482617856 bytes; from rawdata_2019_AAN4_21_to_30_bdf.zip)
dd32f33206ef4095c4c8e2d89492a6a20ed9b3e1b12218921db5f6ae0061739d  AAN4_fp31.bdf  (465798656 bytes; from rawdata_2019_AAN4_31_to_40_bdf.zip)
16ca944afa3a554676a0b9b69ab185cbf9b4bc4c258d8e1a0f37127b593c2f1f  AAN4_fp32.bdf  (484187648 bytes; from rawdata_2019_AAN4_31_to_40_bdf.zip)
f1c2cecae998f0a218f2c0dd87789229e064cfa1b58e006830acee4d7267e5b6  AAN4_fp33.bdf  (500558336 bytes; from rawdata_2019_AAN4_31_to_40_bdf.zip)
633f619f1ea2644cf2466ee4c1aa448042c8ab2bb769ec39801f811938f951d5  AAN4_fp34.bdf  (459743744 bytes; from rawdata_2019_AAN4_31_to_40_bdf.zip)
b3283698e1d5f08415cd933488e65a9e26ea6fb6bd2ccef7ce53034a60001b02  AAN4_fp35.bdf  (458622464 bytes; from rawdata_2019_AAN4_31_to_40_bdf.zip)
a5c0dee704327bd33dacc59064f4087ab2858fd3a2758414fc92df44b7951c74  AAN4_fp36.bdf  (528590336 bytes; from rawdata_2019_AAN4_31_to_40_bdf.zip)
408ccb51187895d03b5490c3bb33874895a3f04d1280fc4d859a01d911645af4  AAN4_fp37.bdf  (442700288 bytes; from rawdata_2019_AAN4_31_to_40_bdf.zip)
37177daf5dd1ed2559938cd0bec9e71380558864d7341a28196918d35f37d8f5  AAN4_fp38.bdf  (452567552 bytes; from rawdata_2019_AAN4_31_to_40_bdf.zip)
9349937fc3770d3ca4eb11a71d66d91df70a665f6b4ceb8640f07894d64dbfcf  AAN4_fp39.bdf  (463107584 bytes; from rawdata_2019_AAN4_31_to_40_bdf.zip)
a156ee76ab3ccd2f4f7b828816ab487b4b253ad359be91572578f80a9de05d0f  AAN4_fp40.bdf  (495400448 bytes; from rawdata_2019_AAN4_31_to_40_bdf.zip)
c3f01577fff89b8d43d3120c95c794dd9c983d96ee39be089a89a162c342cfda  AAN4_fp41.bdf  (508855808 bytes; from rawdata_2019_AAN4_41_to_53_bdf.zip)
19a9b9404741ee7b6d20de753c122adbaf4ef53c841f02121aeaf1a6dc422752  AAN4_fp42.bdf  (534645248 bytes; from rawdata_2019_AAN4_41_to_53_bdf.zip)
c27b041bc4dfafdc4a94ab4f5589bf2287bbf31ca4846380f4f322104d66a042  AAN4_fp43.bdf  (469611008 bytes; from rawdata_2019_AAN4_41_to_53_bdf.zip)
a833d94315ce47d4977076a6b09231f4565e80118880aa4e8f8f1b03373ca010  AAN4_fp44.bdf  (474993152 bytes; from rawdata_2019_AAN4_41_to_53_bdf.zip)
2cee2f756a00f0c2db6985419dc0bc4710b0c68fc16b0c6a05951ce431938643  AAN4_fp45.bdf  (559089152 bytes; from rawdata_2019_AAN4_41_to_53_bdf.zip)
ebf9f24d0a480047301adf49384ac547e4159fc692319df46bff745ef858301f  AAN4_fp46.bdf  (524777984 bytes; from rawdata_2019_AAN4_41_to_53_bdf.zip)
f48e9470440f7921751bef22634f7fdd706bd75b21f997a15e4da962a2b01ac3  AAN4_fp47.bdf  (459743744 bytes; from rawdata_2019_AAN4_41_to_53_bdf.zip)
eb7cf34f37dc16568949403871dade9a9335698b502cb2c66df9dfe84d0eb613  AAN4_fp48.bdf  (459519488 bytes; from rawdata_2019_AAN4_41_to_53_bdf.zip)
555be9bc5a6a2b275f094762415627c288b01394d9fc06c0b57d2ac0d934d28e  AAN4_fp49.bdf  (437093888 bytes; from rawdata_2019_AAN4_41_to_53_bdf.zip)
d588ac41a2ecb71a20ad5422edb54e895f7106d58bc892ac26724deaa37d874f  AAN4_fp51.bdf  (512219648 bytes; from rawdata_2019_AAN4_41_to_53_bdf.zip)
5c6f8bad584cd63f1b83f33900557ad1be6f34fdb7669510d0fa14b6c5cf9cc3  AAN4_fp52.bdf  (524105216 bytes; from rawdata_2019_AAN4_41_to_53_bdf.zip)
b32ef8b0f5b7fc32e1b9f532aa570b73a3b7c7f2d69eca0ef52c0f33e97f8808  AAN4_fp53.bdf  (488897024 bytes; from rawdata_2019_AAN4_41_to_53_bdf.zip)
```

## 2. The authors' scripts, bad-channel list, rejected-trial lists and ICA solutions

`fetch.py scripts` fetched two more files of the same record into `datasets/local/r25_aan4_eeg/authors_scripts/` (md5 checked against figshare; `out/fetch_scripts.log`):

| File | figshare file id | bytes | md5 (ours = figshare) | sha256 |
|---|---|---|---|---|
| `AAN4_Python.zip` | 17566940 | 11,146 | 7ecdd3069090afaebc013820f579df89 | d7570a085c39e9307ccb009a75bc00eceb92fb1ee78e456b6cc4520e934c8b7b |
| `AAN4_MNE.zip` | 17581457 | 140,664,882 | 056edfc344f1758aa53c406c4afab0bb | daeaff160903734170381a7a5e2946721196e63e6ba90143e9a09da0245e6acc |

- **Written out and used:** the `*.py` files (read as text for the trigger codes and the pipeline settings; never imported or run), `bad_cha_AAN4.py` (the authors' interpolated channels, parsed as text), `fif/bad_trials/fpNN.txt` (the trials the authors rejected, by their paper blind to trial type and answer), and `fif/icas/fpNN-ica.fif` (the authors' blink ICA; label-free).
- **Never written out, never opened (105 members):** `fif/evokeds_1hz/fpNN-ave.fif` (the authors' averages by awareness, the labelled result), `fif/covariance/*`, `fwd/forward_solution-fwd.fif`. They remain inside `AAN4_MNE.zip`.
- Not fetched: `AAN4_Supplementary.zip`, the preregistration PDF, `readme.txt`.

### sha256 of the members written out

```
c9447b30052f451bff5727c9cbcb69a2894900c5cdbfb2dab542f7885fd3cf86  AAN4.py  (15267 bytes)
0c4523eaaeaeb7c8ca1afe66912147877d2e8b7bab8ce7073c8031bac6383257  defs/AAN4_defs.py  (2599 bytes)
5e2def776e76dc13b2fe1dabaa608bc04f470302ca5e308cf91afeedf0a68784  defs/AAN4_instructions.py  (3729 bytes)
530fdcde31937d0cb0ad85c52171d3753ef7f6286416c0615d19c0adb8cf5510  defs/mn.py  (13296 bytes)
65a9a1ddc2bd5b84b6b3642355c2486ed9e85ddd9358d6c9ddbe76c54bf4d97a  Analysis_AAN4.py  (25901 bytes)
516dd716a5d6a3b3ce05346f39c2d0da4f6317c7fa0e2fb3bcc4970fdeaed34a  bad_cha_AAN4.py  (427 bytes)
e319fb07ede6b1713d10ce1fb08d24eeafd6645fd9b3e9e33903279102a34274  fif/bad_trials/fp01.txt  (60 bytes)
a9118a0e6d54a1106bebdd3bc4286f9fbb94d8ef366f2c93d43e38a05f2fd56b  fif/bad_trials/fp02.txt  (18 bytes)
a1b985ab249b62ec1731c9878821832aecda868e4fd32feda151f39e4df8c742  fif/bad_trials/fp03.txt  (55 bytes)
e0188795d5c9a24914e68f8b33491b7847dc60c49d90cbfb67eba59cf252a591  fif/bad_trials/fp04.txt  (131 bytes)
b143eeee3838fcb0ee44fcc6bf74a00be6e307b7e8a88bf8c400589038fdb69c  fif/bad_trials/fp05.txt  (70 bytes)
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  fif/bad_trials/fp06.txt  (0 bytes)
8fd37453ab840527ee9d670d1279dd7c28cf3e82775348b756b563c74748d85b  fif/bad_trials/fp07.txt  (100 bytes)
8e6de2ed81cdc93579a61c8fa7a953683e30ba8d97e9d4eaeb5458e7657e08af  fif/bad_trials/fp08.txt  (116 bytes)
5fa1fceb64f95c78fced9e99a75d51f942339f4f3058290278cd40f20324faad  fif/bad_trials/fp09.txt  (93 bytes)
9e6e3fd8073382900b4351a0af9302c6aebdb8ee1890088d850d25ba4d84aff5  fif/bad_trials/fp10.txt  (10 bytes)
9211e869062cec0449f8e607fe8e594bca7d56d87902f922a50af7b0904142a7  fif/bad_trials/fp11.txt  (84 bytes)
f19c70bdb12a138173433a25f6ff7c515b5a7a26337d70ec196c1cced9de12b8  fif/bad_trials/fp12.txt  (18 bytes)
cc2efea0cbfdad6301d170073d4d5e29af7ae5616417668136633a635a4c4727  fif/bad_trials/fp13.txt  (81 bytes)
a616d6ec633d6479b410ce1ccfe95f656fbb8a806f6d92a686fc56460d1bce9c  fif/bad_trials/fp14.txt  (171 bytes)
2267a533cca2671583b5d701d60cdd24118cdfaf19952d6bc24e5ee3c068081d  fif/bad_trials/fp15.txt  (96 bytes)
0f3dd2cc7cbdd0fc440092d900cbc83cad2a69689331121482442fbb85a9b701  fif/bad_trials/fp16.txt  (177 bytes)
1f86d145d9d6f445a35b6bea969847d82976634bc9a3b3d46a2dfc136a2fb13a  fif/bad_trials/fp17.txt  (200 bytes)
cdf7b617b882e6ad04db62f148d6833d0d75163901a08d45a5fcda2bc5f594aa  fif/bad_trials/fp18.txt  (90 bytes)
3b72711a992433c07c9d9eca50f05bfec78fc34573a1029fcf35b73f1bfc575b  fif/bad_trials/fp19.txt  (55 bytes)
96d8098a716cf0fa167e9c3db867e8f80da2251dda2016679a409d1cd6402072  fif/bad_trials/fp20.txt  (89 bytes)
e72094c571226234c23367ff29aa777894603acd39bba46b4a7f1fa340898c7f  fif/bad_trials/fp21.txt  (182 bytes)
fe44533616b642385f0d5e812d99fb9440e0ceb766af21c53bf4d43e0bee78c7  fif/bad_trials/fp22.txt  (162 bytes)
58b64919a0dea8e77b2fd50902f492ffe8ee9f55e13933abb922fccb8ec1988f  fif/bad_trials/fp23.txt  (300 bytes)
c5575d421c9c388fedefa96d2e15b413798536fcfc8787f9d7bc1f174a03cb0b  fif/bad_trials/fp24.txt  (169 bytes)
4ae19751577d24616e016e86b5522f3292837e1b05b4157e6dbc2f7545df02b0  fif/bad_trials/fp25.txt  (218 bytes)
b62caae90ad61bee022c23e77b3b2f6c87cb81393595879e9222c85c7fbf8f5e  fif/bad_trials/fp26.txt  (69 bytes)
913ee78a59b4bc44700871fbe7fdd460fd92a4c62b501d8ef17915042ce81b2f  fif/bad_trials/fp27.txt  (75 bytes)
a56d3a2a9e254d5034a1966927876ac089f2687cf640573b3730b72cade1ae65  fif/bad_trials/fp28.txt  (132 bytes)
17c26cd11ca049cd2664b8fe37f15c5e525912802846e83819ec017b880c847a  fif/bad_trials/fp29.txt  (151 bytes)
f38334832a026e4ad73efc9e6b1b7ce54b11df089aca7ed1e1b9e1e9184639b0  fif/bad_trials/fp30.txt  (51 bytes)
0118b062b0a198fb8c958fdc15d89a23ef9fd56b44e1d0e95cfdde0daaa1c6d7  fif/bad_trials/fp31.txt  (62 bytes)
b255910d6f9854e21931f16fae497ff6711ead1bee373344427c64391e133d7d  fif/bad_trials/fp32.txt  (22 bytes)
ca954f587fa247d1684d72c2de4e9c5e26d478f0f9a2769c1815b2a9d6e13d9d  fif/bad_trials/fp33.txt  (66 bytes)
4656db449670bbfa20e4a55a1387221443097235131350d769046caab2e2cfaa  fif/bad_trials/fp34.txt  (104 bytes)
7b1c98c52c88406af57b2b783f629ea456f7e99a739a26f783a5e2aecf67ff6e  fif/bad_trials/fp35.txt  (30 bytes)
3af27fb1db647583c7abfa31ea5e3c01a01efac4b4de5f4ae0ee536f4af074b7  fif/bad_trials/fp36.txt  (243 bytes)
97a589a61b796efbd4ab1285d47debcd086d8f3dc23a74f4c73cd2b0b881f1fe  fif/bad_trials/fp37.txt  (64 bytes)
07f51c53aaf1aeadc20775277bc4bad2a1eb3e336c7cccb1b78f840ed1eda190  fif/bad_trials/fp38.txt  (57 bytes)
3eab530f2a7aa9838620b11e17d960a8220f3b9a16a411062e065eeddf1b8a77  fif/bad_trials/fp39.txt  (33 bytes)
ce0593da3ab032ae06aa8b70a81227c34ac499d6396d381a165b044ace361973  fif/bad_trials/fp40.txt  (27 bytes)
5a2764c512d36fc38f2fd3253c922f5ab780223518be6367b6451d58d66479af  fif/bad_trials/fp41.txt  (43 bytes)
267d9e054524da2895ffd7959f9a42d361b536e8694bb25964eb0e069d810137  fif/bad_trials/fp42.txt  (26 bytes)
511854f7b89cca318ca49d31308d96393e2bc30b870bbd3584209ea8f5a9d411  fif/bad_trials/fp43.txt  (23 bytes)
740ea1ba4c6b62819c0856fa5af80b5a5b452de5f22b5a514e7ab2d648287eb3  fif/bad_trials/fp44.txt  (133 bytes)
7c4ed4bb537bf03cb4db453ff02e2eb7336dbfc5d048f0b52a314f673c20d7b4  fif/bad_trials/fp45.txt  (77 bytes)
c8a9e3c1998442912206eb3b4161601c76330eaf7b56036290a5a001d6e3f063  fif/bad_trials/fp46.txt  (402 bytes)
bdc150cc1aac474cb024b760ba5dcbbb46a0fd7a7278f0bdc7cb95ea63a1b2c7  fif/bad_trials/fp47.txt  (98 bytes)
d713a64080a10129ba201b3ec3ede8cc0ef555f683b342621fccd1c89f1feb24  fif/bad_trials/fp48.txt  (113 bytes)
65857b0f2ffbf9aba73cab76b8f53d619548980f4edbd225549f673e55e46326  fif/bad_trials/fp49.txt  (9 bytes)
7825c8266722641aa8c70d7adeab302e67ee757374b99065eecd192a357a3fd7  fif/bad_trials/fp51.txt  (94 bytes)
4cca2f99303b7854aaf05583cbae5732785e8fea0cdfa7347976f42016d3b337  fif/bad_trials/fp52.txt  (68 bytes)
0d6c07913c6145842e2e2ca697c4bb267908ae55b91d3276fa3edf8fc517b7cd  fif/bad_trials/fp53.txt  (69 bytes)
46510cdd6a8ef7154d97781678d0c66f3f6585cbc6fcb316942b96f89e96ce60  fif/icas/fp01-ica.fif  (52157 bytes)
f37157dbd53cc7997d1c8505679579d21c0e60caa3ce9e3c60cb7773fa28b71e  fif/icas/fp02-ica.fif  (52551 bytes)
c5254efe0c7e6db971ab9f945f848939672134598900771ec84339a1e0b6bfb2  fif/icas/fp03-ica.fif  (49113 bytes)
65d8277596539f618a128200c0d22be017983570ccd47d4cdae559f61b6124c3  fif/icas/fp04-ica.fif  (49599 bytes)
e84bcca31fce1d8f61c19262f00edd3a13aa709080f166532488bcc03a420832  fif/icas/fp05-ica.fif  (47935 bytes)
77d9753d0b8de4107ae0d17ce32864ce8d3737d75ce120ee398dc4362030ad1a  fif/icas/fp06-ica.fif  (48697 bytes)
0f9e561a6b63f394706ab00458602b46b40810f7232b5a7e48ad42d47f4d858d  fif/icas/fp07-ica.fif  (50137 bytes)
6b427c3910a65811c557aa1302faade045ab6763711bcd6547e8e7320b7f5876  fif/icas/fp08-ica.fif  (49593 bytes)
7294d283e82dc23670931da96fb617a67c9acf653f69fb2c4a803b2d4efa6770  fif/icas/fp09-ica.fif  (52159 bytes)
f885482803d98d3523d7cdd3b571df2b85b45aa70230cf8afacc7b57ce39e22c  fif/icas/fp10-ica.fif  (49593 bytes)
bda73c82768f8921ddca23401b6b2a2cb23ddbd7664fb3daa0af43ed09952af6  fif/icas/fp11-ica.fif  (51777 bytes)
b93045a59ac8ff0c5e5c945cb948dec8304e59c97efea4ffd70596a89c6984f7  fif/icas/fp12-ica.fif  (51777 bytes)
a5a14f8afa6ad1d23630b9cec8934b59d34869b950702fb0f63e3b783196ee97  fif/icas/fp13-ica.fif  (51777 bytes)
be098c62d880d394075674f3ee0c0ecbedfe272ebcafd5b470371993531a7d7c  fif/icas/fp14-ica.fif  (48343 bytes)
6f1347b84d15e4cb6a08249d90e8bed18da3fdfa4a46b21a9d20827ee0a18fee  fif/icas/fp15-ica.fif  (48697 bytes)
e9a15f1f7a781da04275e44440a4bf0c5b6b879903d5a25e2a54b9d81ad69ef5  fif/icas/fp16-ica.fif  (52159 bytes)
7dce2df7b2f0545a7345f37020d984381cd58e61f202daa38e295ea1a44a964e  fif/icas/fp17-ica.fif  (48343 bytes)
8dc659a015a5cf0fc3ee3e5ae79f1b7703cc0fc2f592bb068db84f8859feb2ba  fif/icas/fp18-ica.fif  (48191 bytes)
02bbb78a6ccb3cdf91dd2e866491f31679c187e12fe0e4c81f096f048ec064df  fif/icas/fp19-ica.fif  (51783 bytes)
7d2e775bd756e3683808f49c06f89f259b7c68e40037d00959bda7c1f62de709  fif/icas/fp20-ica.fif  (50143 bytes)
5a4179c8e9a0bc4b7577412c095a54e44be62b9114b946d94c8b4fb59109865f  fif/icas/fp21-ica.fif  (50433 bytes)
c17fe7e9ad73c2db30557b52f2a988c391a381f5bf757bb0541817296fdf77be  fif/icas/fp22-ica.fif  (48191 bytes)
ed83a57de36346c42bda63c6233d1d76ff7045c09e9c585e33d725c7f88d01f9  fif/icas/fp23-ica.fif  (51083 bytes)
27be33f4660d5b4919c37eb5e61ad9f65bef35c66e56f4ac0deffc9300a2411d  fif/icas/fp24-ica.fif  (50433 bytes)
e085f7e126576cf1b2bee1b8d1e3590a253782330b0b88c485b217f21600f021  fif/icas/fp25-ica.fif  (49871 bytes)
52c6e05a6ff4ae89dd02b3b2440a200f38fe7f278cac8d13342fae58ddd95bdb  fif/icas/fp26-ica.fif  (54745 bytes)
dcab5a05a3603bc7ce40540affa05a48de005f4f7241e4702ffffd4e27ab619b  fif/icas/fp27-ica.fif  (51777 bytes)
d1d3716a2acff3bb4d7cfe55472be70ea3e0056bb2dabcbe28077d018eaa306a  fif/icas/fp28-ica.fif  (50137 bytes)
f88c3328ba87fd445dda118a0b1d2eb409e223f2b1b04280e1df66c37b2956fb  fif/icas/fp29-ica.fif  (48697 bytes)
c0364b48e5e7f0b5df8f606d118a329293bdfdb71a297ddb8ec9edf275de1435  fif/icas/fp30-ica.fif  (49345 bytes)
e72f229297101d8b06851d3817e836f1d56ab012eb1f8b36d4b3fe990d50c013  fif/icas/fp31-ica.fif  (50439 bytes)
069679da4e43fc0193c388f5196789ee4a3efefadef37d55ebcb257b4ef85f7c  fif/icas/fp32-ica.fif  (49113 bytes)
3f6cc3b0d9597b3e6124aa177eb8a88ca1e03c2954dd1163fd3f926282b982d4  fif/icas/fp33-ica.fif  (50751 bytes)
32e18cd26097cfd670e303035404287b55d2caee764abd7add2a2a4c8e8333c0  fif/icas/fp34-ica.fif  (54751 bytes)
fada41502d84f0d3f2eba1ad6d29a7700ba9681aab9f5cc901ee2356258576d4  fif/icas/fp35-ica.fif  (51777 bytes)
9e061693b35f0fbb3c060a6f5e7a60f40876660ac798bbcaf5adbb339e9e5222  fif/icas/fp36-ica.fif  (48697 bytes)
f33a86ea6178fbb8908d0734f39b48bbedd6320bbec4aa55f50b1326003e7208  fif/icas/fp37-ica.fif  (50137 bytes)
d08ad0610386e1f58fcaa3e8c7f0f94a001e49d0bd7e9013574d26515e05106d  fif/icas/fp38-ica.fif  (51079 bytes)
31658e51523b5dbfa5ac9ac12e6d69a85b992995b32130aaa1015f86968cc94c  fif/icas/fp39-ica.fif  (48697 bytes)
5e0aef6c62d8bafe5925bc08766f14077dfc998124dc8a7f2888687ced6a0d60  fif/icas/fp40-ica.fif  (48697 bytes)
d3d6fca3afb800c3b5342ac21b154d6b75df6cb40eb130206015aa38496dbdec  fif/icas/fp41-ica.fif  (49351 bytes)
15df593a3bb13f9a055f42bcb7c969ff07fff446a73e5d55b92990019f94c03c  fif/icas/fp42-ica.fif  (49857 bytes)
6cd2d34ce9ace6c7d0caf058d34ac0ca422b29f71ccc4878826a5b2a2475774b  fif/icas/fp43-ica.fif  (47935 bytes)
f4a60b729117991c39100f2ccead21f53cc5b54e7d29e0fff14f02849f957422  fif/icas/fp44-ica.fif  (52551 bytes)
58304077ee01179c03c1b25c3a5d196c57f6203cd90967d47dacea7b6b57a07a  fif/icas/fp45-ica.fif  (52961 bytes)
6b005d4bf17afebd59a905e47a24e65fd95d83429f8adf7a6bc5b7a1754ccbaa  fif/icas/fp46-ica.fif  (48703 bytes)
7928fb0a17cf3b401854f9f1fafc9f7ff23cb6139e8d4daafbeb5118d85612d8  fif/icas/fp47-ica.fif  (49857 bytes)
096c719f80bc330846338418b3be463ff48c647f979697d15899f5ce90460458  fif/icas/fp48-ica.fif  (47935 bytes)
f84f3225b8929b9f9113bc111cf581a8653ea03e4602158821763dd20fae53df  fif/icas/fp49-ica.fif  (50745 bytes)
4f5ea16d37781206d753f6e6188df1c8c9fce320fa11bdcf2cee1a9a0cb225a4  fif/icas/fp51-ica.fif  (50137 bytes)
202499911c37b0e7680d0aa6f9145c2e066461b7e8d8d0028b3c0f1b1401901e  fif/icas/fp52-ica.fif  (49593 bytes)
32c940a1f4d86cd97d7a341aed4133f08e882eb35bda51179be01dfe5b518dfc  fif/icas/fp53-ica.fif  (54745 bytes)
ca72ea54be12650b685293950fdb880754cafed72eaa195711fbcea25d7cfcea  ICA_raw_AAN4.py  (4476 bytes)
46910954b7164c0ba691def231c2214c60343ee0b5ffed69ab8733b078a07cf8  Preprocess_AAN4.py  (5098 bytes)
70af8e2c964e20674fa818822c612fd4577cfd1755ee0d512a9c130f8fae8795  rejectvisual.py  (5113 bytes)
9cab653f30683cd6c85251fd561b2b8eebad80f0abde2bba905060e5a34674c5  source_localization_AAN4.py  (2553 bytes)
6dde65099ad7db228fd9f7c8b99a0f5a9997bf3070d09b488f1d7aa81f41c221  trialfun_AAN4.py  (5972 bytes)
```

## 3. Derived files

`prep.py` writes one file per subject to `datasets/local/r25_aan4_eeg/prep/fpNN.npz` (single-trial amplitudes; not redistributed). Their sha256 values are in `inputs_manifest.txt`, with those of the logs, the bad-channel list, the rejected-trial lists and the ICA files. Each prep file stores the sha256 of the recording it was made from.

## 4. Build notes

- During the build one recording (`AAN4_fp01.bdf`) was also inflated into `/tmp` to test the reader, and the paper's full text (Europe PMC XML) was fetched into `/tmp` to read the methods. Both were outside the repository; the recording copy was deleted.
- `fetch.py scripts` was run twice: the first run wrote only text members; its folder was removed and the run repeated to add the ICA files. `out/fetch_scripts.log` is the second run.
- `fetch.py` (download) now refuses to run again, because the directory holds the unpacked files.
