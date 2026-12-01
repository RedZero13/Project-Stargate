"""All voiced lines (rewritten 2026-11-29 to sound spoken: fragments, hesitation, each character's own voice) (Kokoro, offline). id -> (voice, speed, text). Max = am_echo (early 20s), Jaz = af_sarah,
Emilia = af_sky, police radio = am_onyx. Run: .venv/bin/python lines.py  -> out/vo/VO_<id>.wav"""
LINES = {
    # prologue: the call
    'jaz_1': ('af_sarah', 1.0, "Max Hunt? Don't, please, don't hang up. You don't know me. My name's Jaz. I worked for the people who have your sister."),
    'jaz_2': ('af_sarah', 1.0, "Emilia's alive. She never made it to that foster home, Max. She's under Saint Brigid's. The clinic. At the end of your street."),
    'jaz_3': ('af_sarah', 1.05, "They're cleaning it out tonight. The files, the drives... the kids. All of it. The front door's unlocked. I made sure. Please. Go."),
    'max_phone': ('am_echo', 0.95, "Wait. Em's alive? Hello? ...Hello?"),
    # prologue: new beats on Main Street
    'max_city_1': ('am_echo', 1.0, "Six days staring at that letter. 'We regret to inform you.' And now some stranger says she's two blocks away. Okay. Okay, Em. Hold on."),
    'radio_1': ('am_onyx', 1.1, "All units, Main Street is closed. State quarantine is in effect. You see anyone out there, you do not engage. Repeat, do not engage."),
    'max_city_2': ('am_echo', 1.0, "Missing. Missing. God... they're all kids. Every one of them came out of state care. Same as Em."),
    'max_city_3': ('am_echo', 1.05, "Hey! Hey, wait! Em? ...Emilia!"),
    'jaz_4': ('af_sarah', 1.05, "Max, it's me again. Whatever you just saw out there, don't follow it. I mean it. Get inside. Please."),
    'max_city_4': ('am_echo', 0.95, "Saint Brigid's. Every light's on... and nobody's home."),
    # clinic / labs cutscenes
    'max_f1': ('am_echo', 1.0, "Hello? ...Anyone? They brought her here. I know they did. I saw the ambulance."),
    'max_b9': ('am_echo', 0.95, "Em... if you can hear me... I'm still coming. I don't care how far down this goes."),
    'max_b12': ('am_echo', 0.95, "Oh, God. These were kids. They were just kids."),
    'max_b15': ('am_echo', 0.9, "Hey. Hey, it's okay. It's me. I'm taking you home. All of you, alright? Nobody's staying down here."),
    'emilia_1': ('af_sky', 1.0, "Max? ...You came. They said you forgot about me. They said it every single day."),
    'emilia_2': ('af_sky', 0.95, "The others are like me now. There's a light in my head, Max. It's so bright. Please don't let them turn it off."),
    # choices
    'paramedic': ('bm_george', 0.9, "Lift... first floor. Service lift. The kid's drawing, on the nurses' glass... that's the order. Trust me."),
    'nurse_okafor': ('af_bella', 1.05, "Oh, thank God. Thank God. There's a med kit in the nurses' station on B2. Take it. And if a floor ever goes quiet... don't trust it."),
    'guard_hale': ('am_adam', 0.95, "Easy. Easy. You're not one of them. ...Alright. My squad's on B9. I'll tell them to hold fire. There's ammo by the lift. Don't make me regret this."),
    # New Game+ only: Emilia's echoes (hints toward the hidden ending)
    'echo_1': ('af_sky', 0.9, "Max... the medicine on this floor. Leave it. We need it more than you do."),
    'echo_2': ('af_sky', 0.9, "The nurse knows the way out. Let her go, Max."),
    'echo_3': ('af_sky', 0.9, "Tell them. Tell everyone what they did to us."),
    # NPC arcs
    'leo_2': ('bm_george', 0.85, "I drove her in. Your sister. Three weeks ago. She held my hand the whole way. If you find a little girl called Sofi... tell her Daddy's sorry. Tell her I was coming."),
    'okafor_b5': ('af_bella', 1.0, "You came back for me. Then I owe you the truth. I put them to sleep. Every night. The little ones. Lantern paid for my son's treatment, and I told myself they were just sick children. Can you forgive that? Because I can't."),
    'okafor_forgive': ('af_bella', 0.95, "Then I'll carry them out. Every one of them, with my own hands. When you get to the bottom... I'll be there."),
    'okafor_condemn': ('af_bella', 0.95, "No. ...No, you're right. I don't get to ask you that."),
    'hale_b12': ('am_adam', 0.9, "Hunt. Heh. Told you I'd hold the line. The bite's spreading. I can feel it in my teeth, man. I don't... I don't want to be one of those things."),
    'hale_mercy': ('am_adam', 0.85, "Thanks, kid. ...Go find your sister."),
    'hale_stand': ('am_adam', 0.95, "One round's all I need. Go. Whatever comes down that corridor goes through me first."),
    'jaz_wards': ('af_sarah', 1.0, "Max. You're in the wards now. Before you trust another word I say, you need to know something. I wrote the dosing schedules. For those children. Me."),
    'jaz_deep': ('af_sarah', 1.0, "Her cell's L-03. The others are Noor, Theo, Mila, Sofi and Ivy. I named them myself... because nobody else ever bothered to."),
    'jaz_reveal': ('af_sarah', 0.9, "My name's Jasmine Halvorsen. Doctor Halvorsen... is my father. Every door you opened tonight, I should have opened years ago."),
    # flashbacks (docs/narrative/FLASHBACKS.md); young Em = af_sky faster, young Max = am_echo faster
    'flash_carousel_1': ('af_sky', 1.25, "Max! Max, look! I'm going faster than you!"),
    'flash_carousel_2': ('am_echo', 1.1, "Where'd she go... where'd she... okay. Okay. There you are."),
    'flash_carousel_3': ('af_sky', 1.15, "You looked so scared. ...Will you always find me?"),
    'flash_carousel_4': ('am_echo', 1.05, "Always. That's the rule. I always find you."),
    'flash_train_1': ('am_echo', 1.0, "She's asleep. Don't wake her up just to tell her where she's going."),
    'flash_train_2': ('bf_emma', 1.0, "Mister Hunt, you're seventeen. In four months the state..."),
    'flash_train_3': ('am_echo', 0.95, "In four months I'm eighteen. Nobody's splitting us up. Nobody."),
    'flash_letter_1': ('am_echo', 0.95, "'We regret to inform you that the placement did not proceed.' Did not proceed. What does that even mean?"),
    'flash_letter_2': ('am_echo', 0.9, "I should've called. I should've called every week."),
    'flash_torch_1': ('af_sky', 0.95, "That's you. You've got a torch because it's dark down here. You're coming down the stairs."),
    'flash_torch_2': ('af_bella', 1.0, "Lights out, L-03."),
    'flash_torch_3': ('af_sky', 0.95, "He's coming. I drew him so he'd know the way."),
    'flash_dorm_1': ('af_nicole', 1.05, "My dad's coming. He drives the ambulance. He's just late."),
    'flash_dorm_2': ('am_puck', 1.0, "Nobody's coming. Nobody ever comes."),
    'flash_dorm_3': ('af_sky', 0.95, "Mine is. My brother. He always finds me. That's the rule."),
    'flash_always_1': ('af_sky', 0.9, "You looked so scared every time I went round. I used to go round again, just so you'd look at me like that."),
    'flash_always_2': ('af_sky', 0.85, "Always, Max. You said always."),
}
if __name__ == '__main__':
    import os, soundfile as sf
    from kokoro_onnx import Kokoro
    D = os.path.dirname(os.path.abspath(__file__))
    k = Kokoro(os.path.join(D, 'models/kokoro-v1.0.onnx'), os.path.join(D, 'models/voices-v1.0.bin'))
    os.makedirs(os.path.join(D, 'out/vo'), exist_ok=True)
    for i, (v, sp, t) in LINES.items():
        s, sr = k.create(t, voice=v, speed=sp, lang='en-us')
        sf.write(os.path.join(D, 'out/vo/VO_%s.wav' % i), s, sr, subtype='PCM_16'); print(i, round(len(s) / sr, 1))
