"""Build one FiveM resource via fivem-audiobuild, then verify both binaries."""

import os
import re
import shutil
import subprocess
import tempfile
import wave
import xml.etree.ElementTree as ET
from pathlib import Path


def tool_command(explicit=None):
    tool = explicit or os.environ.get("FIVEM_AUDIOBUILD") or shutil.which("audiobuild")
    path = Path(tool or "~/.local/share/fivem-audiobuild/audiobuild.dll").expanduser().resolve()
    if not path.is_file():
        raise ValueError(
            "FiveM export needs fivem-audiobuild. Pass --builder PATH to its DLL or executable"
        )
    if path.suffix.lower() == ".dll":
        if not shutil.which("dotnet"):
            raise ValueError("install the .NET 8 runtime to use a builder DLL")
        return ["dotnet", str(path)]
    if not os.access(path, os.X_OK):
        raise ValueError("builder must be executable")
    return [str(path)]


def game_id(text):
    """GTA's lowercase Jenkins name ID. AWC stores only its low 29 bits."""
    h = 0
    for b in text.lower().encode("ascii"):
        h = (h + b) * 1025 & 0xFFFFFFFF
        h ^= h >> 6
    h = h * 9 & 0xFFFFFFFF
    return ((h ^ (h >> 11)) * 32769) & 0xFFFFFFFF


def record_id(text):
    return int(text[5:], 16) if re.fullmatch("hash_[0-9a-fA-F]{8}", text) else game_id(text)


def identifier(name):
    if not re.fullmatch("[a-z][a-z0-9_]{0,31}", name) or name.startswith("hash_"):
        raise ValueError(
            f"{name!r}: use 1 to 32 lowercase letters, digits or underscores, letter first, no hash_ prefix"
        )
    return name


def pcm(path):
    with wave.open(str(path), "rb") as w:
        if w.getnchannels() != 1 or w.getsampwidth() != 2 or w.getframerate() not in (44100, 48000):
            raise ValueError(f"expected a mono 44.1 or 48 kHz PCM16 WAV: {path.name}")
        samples = w.readframes(w.getnframes())
        if not samples or len(samples) != 2 * w.getnframes():
            raise ValueError(f"empty or truncated WAV: {path.name}")
        return w.getframerate(), samples


def definitions(bank, inputs, work):
    container = f"dlc_{bank}/{bank}"
    awc = ET.fromstring(
        '<AudioWaveContainer><Version value="1"/><ChunkIndices value="True"/>'
        "<Streams/></AudioWaveContainer>"
    )
    rel = ET.fromstring('<Dat54><Version value="67865932"/><ContainerPaths/><Items/></Dat54>')
    ET.SubElement(rel.find("ContainerPaths"), "Item").text = f"DLC_{bank.upper()}\\{bank}"
    records = rel.find("Items")
    soundset = ET.fromstring(
        f'<Item type="SoundSet"><Name>{bank}_set</Name>'
        '<Header><Flags value="0xAAAAAAAA"/></Header><SoundSets/></Item>'
    )
    for event, path in inputs.items():
        rate, samples = pcm(path)
        key = f"{bank}_{event}"
        # Rewrap headers to remove metadata between fmt and data without resampling.
        with wave.open(str(work / f"{event}.wav"), "wb") as w:
            w.setparams((1, 2, rate, len(samples) // 2, "NONE", "not compressed"))
            w.writeframes(samples)
        stream = ET.SubElement(awc.find("Streams"), "Item")
        ET.SubElement(stream, "Name").text = key
        ET.SubElement(stream, "FileName").text = f"{event}.wav"
        chunks = ET.SubElement(stream, "Chunks")
        for kind in ("peak", "data", "format"):
            chunk = ET.SubElement(chunks, "Item")
            ET.SubElement(chunk, "Type").text = kind
        ET.SubElement(chunk, "Codec").text = "PCM"
        for name, value in [
            ("Samples", len(samples) // 2),
            ("SampleRate", rate),
            ("Headroom", 0),
            ("PlayBegin", 0),
            ("PlayEnd", 0),
            ("LoopBegin", 0),
            ("LoopEnd", 0),
            ("LoopPoint", -1),
        ]:
            ET.SubElement(chunk, name, value=str(value))
        ET.SubElement(chunk, "Peak", unk="0")
        records.append(
            ET.fromstring(
                f'<Item type="SimpleSound"><Name>{key}_sfx</Name><Header><Flags value="0x00000000"/>'
                f"</Header><ContainerName>{container}</ContainerName><FileName>{key}</FileName>"
                '<WaveSlotIndex value="0"/></Item>'
            )
        )
        link = ET.SubElement(soundset.find("SoundSets"), "Item")
        ET.SubElement(link, "ScriptName").text = event
        ET.SubElement(link, "ChildSound").text = key + "_sfx"
    records.append(soundset)
    for name, root in (("bank", awc), ("sounds", rel)):
        ET.indent(root)
        ET.ElementTree(root).write(work / f"{name}.xml", encoding="utf-8", xml_declaration=True)


def verify(bank, inputs, back):
    xml = ET.parse(back / (bank + ".awc.xml"))
    rel = ET.parse(back / "sounds.xml")
    streams = {record_id(s.findtext("Name")): s for s in xml.findall("./Streams/Item")}
    records = {
        record_id(s.findtext("Name")): s for s in rel.findall("./Items/Item[@type='SimpleSound']")
    }
    sets = rel.findall("./Items/Item[@type='SoundSet']")
    if len(sets) != 1 or record_id(sets[0].findtext("Name")) != game_id(bank + "_set"):
        raise ValueError("unexpected sound set on readback")
    events = {
        record_id(e.findtext("ScriptName")): record_id(e.findtext("ChildSound"))
        for e in sets[0].findall("./SoundSets/Item")
    }
    if not len(events) == len(inputs) == len(streams) == len(records):
        raise ValueError("missing or duplicate event, sound or stream on readback")
    for event, path in inputs.items():
        key = f"{bank}_{event}"
        record = records[events[game_id(event)]]
        stream = streams[game_id(key) & 0x1FFFFFFF]
        if (
            record_id(record.findtext("FileName")) != game_id(key)
            or record_id(record.findtext("ContainerName")) != game_id(f"dlc_{bank}/{bank}")
            or stream.find(".//LoopPoint").get("value") != "-1"
            or pcm(back / stream.findtext("FileName")) != pcm(path)
        ):
            raise ValueError(f"incorrect event routing, loop point or PCM on readback: {event}")


def pack(output, files, builder=None):
    """Stage off to the side. Publish only verified files, never replace a resource."""
    output = Path(output).absolute()
    if output.exists():
        raise FileExistsError(f"choose a new resource folder: {output}")
    bank = identifier(output.name)
    inputs = {identifier(f.stem): f for f in map(Path, files)}
    if not inputs or len(inputs) != len(files):
        raise ValueError("provide one or more files with distinct stems")
    command = tool_command(builder)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        work = Path(tmp)
        stage = work / "resource"
        back = work / "readback"
        awc = stage / f"sfx/dlc_{bank}/{bank}.awc"
        rel = stage / f"audio/{bank}_sounds.dat54.rel"
        definitions(bank, inputs, work)
        for args in [
            ("awc", work / "bank.xml", work, awc),
            ("rel", work / "sounds.xml", rel),
            ("checkstreams", rel, awc),
            ("readawc", awc, back),
            ("readrel", rel, back / "sounds.xml"),
        ]:
            result = subprocess.run(
                [*command, *args], capture_output=True, text=True, timeout=90, check=False
            )
            if result.returncode:
                raise ValueError(f"{args[0]} failed: {(result.stderr or result.stdout).strip()}")
        verify(bank, inputs, back)
        (stage / "fxmanifest.lua").write_text(
            "fx_version 'cerulean'\ngame 'gta5'\n\n"
            f"files {{ 'audio/{rel.name}', 'sfx/dlc_{bank}/{awc.name}' }}\n"
            f"data_file 'AUDIO_SOUNDDATA' 'audio/{bank}_sounds.dat'\n"
            f"data_file 'AUDIO_WAVEPACK' 'sfx/dlc_{bank}'\n",
            encoding="utf-8",
        )
        stage.rename(output)
    print(f"Verified {bank}_set in DLC_{bank.upper()}\\{bank}: {', '.join(inputs)}")
