# 낡은 도서관 · 외계 기술 테마 장비 16종 자바 파일 만들기 (12-08 밤). 한 번 만들고 손으로 고쳐도 됨
import os
ROOT = '/home/claude/shattered-pixel-dungeon/core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/items/'
HDR = """/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 전용 장비 ({theme})
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.{pkg};

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.*;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.ParallelGear;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.ThemeFx;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

"""
GLOW = """
	private static final ItemSprite.Glowing GOLDEN = new ItemSprite.Glowing( 0xFFD45A, 2f );

	@Override
	public ItemSprite.Glowing glowing() {
		ItemSprite.Glowing g = super.glowing();
		return g != null ? g : Gacha.glow( this, GOLDEN );
	}
"""
MASTER_W = "\t\t//어나더 마스터: 뒤튼 효과\n\t\tif (masterForged) return super.proc( attacker, defender, ParallelGear.onHit( this, attacker, defender, damage ) );\n"
MASTER_A = "\t\t//어나더 마스터: 뒤튼 효과\n\t\tif (masterForged) return ParallelGear.onDefend( this, attacker, defender, super.proc( attacker, defender, damage ) );\n"

ITEMS = [
 # (class, pkg, theme, image, star, comment, fields, extra, proc)
 ("QuillDagger", "weapon.melee", "낡은 도서관", "QUILL_DAGGER", 4,
  "깃펜 단검 (4티어, 4성): 30% 잉크 번짐 — 3턴 저주(명중·회피 하락)",
  "hitSound = Assets.Sounds.HIT_STAB;\n\t\thitSoundPitch = 1.2f;\n\t\ttier = 4;",
  "\t@Override\n\tpublic int max( int lvl ) {\n\t\treturn 4 * (tier + 1) + lvl * tier;\n\t}\n",
  "\t\tif (Random.Float() < 0.30f){\n\t\t\tBuff.prolong( defender, Hex.class, 3f );\n\t\t\tThemeFx.say( defender, 0x8090C0, Messages.get( this, \"ink\" ) );\n\t\t}\n"),
 ("TomeMace", "weapon.melee", "낡은 도서관", "TOME_MACE", 4,
  "고서 철퇴 (4티어, 4성): 쇠사슬에 매단 두꺼운 고서. 20% 3턴 어지러움",
  "hitSound = Assets.Sounds.HIT_CRUSH;\n\t\thitSoundPitch = 0.9f;\n\t\ttier = 4;",
  "",
  "\t\tif (Random.Float() < 0.20f){\n\t\t\tBuff.prolong( defender, Vertigo.class, 3f );\n\t\t\tThemeFx.say( defender, 0xE0C890, Messages.get( this, \"thud\" ) );\n\t\t}\n"),
 ("LibrarianRobe", "armor", "낡은 도서관", "LIBRARIAN_ROBE", 4,
  "사서의 로브 (4티어 갑옷, 4성): 주문서를 읽으면 보호막 5+2×강화 (ThemeFx.onScrollRead)",
  None, None, None),
 ("ForbiddenGrimoire", "weapon.melee", "낡은 도서관", "FORBIDDEN_GRIMOIRE", 5,
  "금지된 마도서 (5티어, 5성): 쇠 장정의 마도서로 내리침. 20% 금지된 주문 — 불·냉기·피해 +50% 중 하나",
  "hitSound = Assets.Sounds.HIT_CRUSH;\n\t\thitSoundPitch = 0.8f;\n\t\ttier = 5;",
  "",
  "\t\tif (Random.Float() < Gacha.luck( this, 0.20f )){\n\t\t\tswitch (Random.Int( 3 )){\n\t\t\t\tcase 0: Buff.affect( defender, Burning.class ).reignite( defender ); break;\n\t\t\t\tcase 1: Buff.prolong( defender, Chill.class, 4f ); break;\n\t\t\t\tdefault: damage = Math.round( damage * 1.5f ); break;\n\t\t\t}\n\t\t\tThemeFx.say( defender, 0xB070FF, Messages.get( this, \"spell\" ) );\n\t\t}\n"),
 ("CandleStaff", "weapon.melee", "낡은 도서관", "CANDLE_STAFF", 5,
  "촛대 지팡이 (5티어, 5성): 칠 때마다 영웅 둘레가 밝아짐(빛 10턴), 20% 불",
  "hitSound = Assets.Sounds.HIT_CRUSH;\n\t\thitSoundPitch = 1.1f;\n\t\ttier = 5;",
  "",
  "\t\tif (Random.Float() < Gacha.luck( this, 0.20f )){\n\t\t\tBuff.affect( defender, Burning.class ).reignite( defender );\n\t\t}\n"),
 ("BookmarkRapier", "weapon.melee", "낡은 도서관", "BOOKMARK_RAPIER", 5,
  "책갈피 레이피어 (5티어, 5성): 적을 쓰러뜨리면 책갈피를 꽂아 5턴 안의 다음 공격 2배",
  "hitSound = Assets.Sounds.HIT_STAB;\n\t\thitSoundPitch = 1.1f;\n\t\ttier = 5;",
  "",
  None),
 ("ArchivePlate", "armor", "낡은 도서관", "ARCHIVE_PLATE", 5,
  "봉인된 서고 갑옷 (5티어 갑옷, 5성): 맞을 때 20% 공격자 2턴 속박",
  None, None, None),
 ("RuneBookmark", "weapon.missiles", "낡은 도서관", "RUNE_BOOKMARK", 5,
  "룬 책갈피 (5티어 투척, 5성, 2개): 25% 룬 폭발 — 둘레 적에게 피해 절반",
  "hitSound = Assets.Sounds.HIT_STAB;\n\t\thitSoundPitch = 1.3f;\n\t\ttier = 5;\n\t\tbaseUses = 12;",
  "\t@Override\n\tpublic int defaultQuantity() {\n\t\treturn 2;\n\t}\n",
  "\t\tif (Random.Float() < Gacha.luck( this, 0.25f )){\n\t\t\tThemeFx.blast( attacker, defender.pos, 1, Math.round( damage * 0.5f ), this, defender );\n\t\t\tThemeFx.say( defender, 0xB070FF, Messages.get( this, \"rune\" ) );\n\t\t}\n"),
 ("PlasmaCutter", "weapon.melee", "외계 기술", "PLASMA_CUTTER", 4,
  "플라스마 커터 (4티어, 4성): 25% 용융 — 불",
  "hitSound = Assets.Sounds.HIT_SLASH;\n\t\thitSoundPitch = 1.3f;\n\t\ttier = 4;",
  "",
  "\t\tif (Random.Float() < 0.25f){\n\t\t\tBuff.affect( defender, Burning.class ).reignite( defender );\n\t\t\tThemeFx.say( defender, 0x60F0FF, Messages.get( this, \"melt\" ) );\n\t\t}\n"),
 ("GravityDisc", "weapon.missiles", "외계 기술", "GRAVITY_DISC", 4,
  "반중력 원반 (4티어 투척, 4성, 3개): 맞은 적을 2칸 밀어냄",
  "hitSound = Assets.Sounds.HIT;\n\t\thitSoundPitch = 1.4f;\n\t\ttier = 4;\n\t\tbaseUses = 12;",
  "\t@Override\n\tpublic int defaultQuantity() {\n\t\treturn 3;\n\t}\n",
  "\t\tif (attacker != null) ThemeFx.knockLater( defender, attacker.pos, 2, this );\n"),
 ("EnergySuit", "armor", "외계 기술", "ENERGY_SUIT", 4,
  "에너지 장갑복 (4티어 갑옷, 4성): 맞을 때 25% 에너지 차폐 — 피해 3+강화 줄임",
  None, None, None),
 ("PhotonBlade", "weapon.melee", "외계 기술", "PHOTON_BLADE", 5,
  "광자 검 (5티어, 5성): 20% 관통 — 대상 바로 뒤의 적도 피해 절반",
  "hitSound = Assets.Sounds.HIT_SLASH;\n\t\thitSoundPitch = 1.25f;\n\t\ttier = 5;",
  "",
  "\t\tif (Random.Float() < Gacha.luck( this, 0.20f )){\n\t\t\tint behind = defender.pos + (defender.pos - attacker.pos);\n\t\t\tChar b = com.shatteredpixel.shatteredpixeldungeon.actors.Actor.findChar( behind );\n\t\t\tif (Dungeon.level.adjacent( attacker.pos, defender.pos ) && ThemeFx.foe( attacker, b )) b.damage( Math.round( damage * 0.5f ), this );\n\t\t\tThemeFx.say( defender, 0x60F0FF, Messages.get( this, \"pierce\" ) );\n\t\t}\n"),
 ("GravityHammer", "weapon.melee", "외계 기술", "GRAVITY_HAMMER", 5,
  "중력 망치 (5티어, 5성, 느림): 25% 중력 붕괴 — 대상 둘레 적에게 피해 절반",
  "hitSound = Assets.Sounds.HIT_CRUSH;\n\t\thitSoundPitch = 0.7f;\n\t\ttier = 5;\n\t\tDLY = 1.5f;",
  "\t@Override\n\tpublic int max( int lvl ) {\n\t\treturn Math.round( 6.67f * (tier + 1) ) + lvl * Math.round( 1.33f * (tier + 1) );\n\t}\n",
  "\t\tif (Random.Float() < Gacha.luck( this, 0.25f )){\n\t\t\tThemeFx.splash( attacker, defender.pos, Math.round( damage * 0.5f ), this, defender );\n\t\t\tThemeFx.say( defender, 0xA080FF, Messages.get( this, \"collapse\" ) );\n\t\t}\n"),
 ("NanoArmor", "armor", "외계 기술", "NANO_ARMOR", 5,
  "나노 갑옷 (5티어 갑옷, 5성): 맞을 때 20% 나노 수복 — 최대 체력 5% 회복",
  None, None, None),
 ("QuantumSpear", "weapon.melee", "외계 기술", "QUANTUM_SPEAR", 5,
  "양자 창 (5티어, 5성, 두 칸): 15% 위상 전이 — 대상을 무작위 곳으로 날림(보스 제외)",
  "hitSound = Assets.Sounds.HIT_STAB;\n\t\thitSoundPitch = 0.9f;\n\t\ttier = 5;\n\t\tDLY = 1.5f;\n\t\tRCH = 2;",
  "\t@Override\n\tpublic int max( int lvl ) {\n\t\treturn Math.round( 6.67f * (tier + 1) ) + lvl * Math.round( 1.33f * (tier + 1) );\n\t}\n",
  "\t\tif (Random.Float() < Gacha.luck( this, 0.15f ) && !ThemeFx.boss( defender )){\n\t\t\tThemeFx.teleportLater( defender );\n\t\t\tThemeFx.say( defender, 0x60F0FF, Messages.get( this, \"phase\" ) );\n\t\t}\n"),
 ("PlasmaGrenade", "weapon.missiles", "외계 기술", "PLASMA_GRENADE", 5,
  "플라스마 수류탄 (5티어 투척, 5성, 2개): 맞으면 터져 둘레 적에게 피해 절반",
  "hitSound = Assets.Sounds.BLAST;\n\t\thitSoundPitch = 1.2f;\n\t\ttier = 5;\n\t\tbaseUses = 12;",
  "\t@Override\n\tpublic int defaultQuantity() {\n\t\treturn 2;\n\t}\n",
  "\t\tThemeFx.blast( attacker, defender.pos, 1, Math.round( damage * 0.5f ), this, defender );\n"),
]

ARMOR = {
 "LibrarianRobe": (4, ""),
 "ArchivePlate": (5, "\t\tif (attacker != null && attacker != defender && attacker.isAlive() && Random.Float() < Gacha.luck( this, 0.20f )){\n\t\t\tBuff.prolong( attacker, Roots.class, 2f );\n\t\t\tThemeFx.say( attacker, 0xB070FF, Messages.get( this, \"seal\" ) );\n\t\t}\n"),
 "EnergySuit": (4, "\t\tif (damage > 0 && Random.Float() < 0.25f){\n\t\t\tdamage = Math.max( 0, damage - (3 + buffedLvl()) );\n\t\t\tThemeFx.say( defender, 0x60F0FF, Messages.get( this, \"shield\" ) );\n\t\t}\n"),
 "NanoArmor": (5, "\t\tif (defender.isAlive() && Random.Float() < Gacha.luck( this, 0.20f )){\n\t\t\tThemeFx.heal( defender, Math.max( 1, Math.round( defender.HT * 0.05f ) ) );\n\t\t}\n"),
}

for (cls, pkg, theme, img, star, comment, fields, extra, proc) in ITEMS:
    path = ROOT + pkg.replace('.', '/') + '/' + cls + '.java'
    s = HDR.format(theme=theme, pkg=pkg)
    s += "//" + comment + "\n"
    if pkg == "armor":
        tier, body = ARMOR[cls]
        s += f"public class {cls} extends Armor {{\n\n\t{{\n\t\timage = ItemSpriteSheet.{img};\n\t\tbones = false;\n\t}}\n\n\tpublic {cls}() {{\n\t\tsuper( {tier} );\n\t}}\n"
        if body:
            s += "\n\t@Override\n\tpublic int proc( Char attacker, Char defender, int damage ) {\n" + MASTER_A + "\t\tdamage = super.proc( attacker, defender, damage );\n" + body + "\t\treturn damage;\n\t}\n"
        if star == 5: s += GLOW
        s += "}\n"
    else:
        base = "MeleeWeapon" if pkg == "weapon.melee" else "MissileWeapon"
        s += f"public class {cls} extends {base} {{\n\n\t{{\n\t\timage = ItemSpriteSheet.{img};\n\t\t{fields}\n\t\tbones = false;\n\t}}\n\n"
        s += extra
        if cls == "BookmarkRapier":
            s += ("\n\t@Override\n\tpublic int proc( Char attacker, Char defender, int damage ) {\n" + MASTER_W +
                  "\t\tBookmark bm = attacker.buff( Bookmark.class );\n\t\tif (bm != null){\n\t\t\tbm.detach();\n\t\t\tdamage *= 2;\n\t\t\tThemeFx.say( defender, 0xE0C890, Messages.get( this, \"continue\" ) );\n\t\t}\n"
                  "\t\tif (damage >= defender.HP + defender.shielding()) Buff.prolong( attacker, Bookmark.class, 5f );\n"
                  "\t\treturn super.proc( attacker, defender, damage );\n\t}\n\n"
                  "\tpublic static class Bookmark extends FlavourBuff {\n\t\t{\n\t\t\ttype = buffType.POSITIVE;\n\t\t}\n\n\t\t@Override\n\t\tpublic int icon() {\n\t\t\treturn BuffIndicator.UPGRADE;\n\t\t}\n\n\t\t@Override\n\t\tpublic void tintIcon( Image icon ) {\n\t\t\ticon.hardlight( 0xE0C890 );\n\t\t}\n\n\t\t@Override\n\t\tpublic float iconFadePercent() {\n\t\t\treturn Math.max( 0, (5f - visualcooldown()) / 5f );\n\t\t}\n\t}\n")
        else:
            body = proc
            if cls == "CandleStaff":
                body = "\t\tBuff.prolong( attacker, Light.class, 10f );\n" + body
            s += "\n\t@Override\n\tpublic int proc( Char attacker, Char defender, int damage ) {\n" + MASTER_W + body + "\t\treturn super.proc( attacker, defender, damage );\n\t}\n"
        if star == 5: s += GLOW
        s += "}\n"
    open(path, 'w').write(s)
    print('wrote', path.split('items/')[1])
