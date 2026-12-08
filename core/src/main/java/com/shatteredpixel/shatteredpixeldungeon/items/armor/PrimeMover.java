/*
 * Shattered Pixel Dungeon 모드: 마스터의 6성 전설 장비 (스팀펑크 공방)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.armor;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Haste;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfBlastWave;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

//증기 거신 갑주 '프라임 무버' (6티어 방어력 갑옷, 마스터의 6성 전설 장비 · 스팀펑크 공방)
//등에 보일러와 굴뚝 두 개를 지고, 가슴에 압력계가 달린 황동 중갑.
// - 방어력은 6티어 (필요한 힘도 6티어), 겉모습은 5티어 갑옷
// - 맞을 때마다 압력 +1. 4가 되면 '증기 분출': 둘레 적 모두에게 갑옷 방어력만큼 피해 + 2칸 밀침,
//   자신은 3턴 가속. 압력은 0으로
public class PrimeMover extends Armor {

	public static final int PRESSURE_MAX = 4;
	public static final float HASTE_TURNS = 3f;

	private int pressure = 0;

	{
		image = ItemSpriteSheet.PRIME_MOVER;
		bones = false;
		unique = true;
	}

	public PrimeMover() {
		super( 5 );
	}

	@Override
	public int DRMax( int lvl ) {
		return Math.round( super.DRMax( lvl ) * 6f / 5f );
	}

	@Override
	public int STRReq( int lvl ) {
		return STRReq( 6, lvl );
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		damage = super.proc( attacker, defender, damage );
		pressure++;
		if (pressure >= PRESSURE_MAX && defender.isAlive()){
			pressure = 0;
			vent( defender );
		}
		updateQuickslot();
		return damage;
	}

	private void vent( Char owner ){
		if (owner.sprite != null && owner.sprite.visible){
			owner.sprite.showStatus( 0xF0B870, Messages.get( this, "vent" ) );
			owner.sprite.emitter().burst( Speck.factory( Speck.STEAM ), 18 );
		}
		Sample.INSTANCE.play( Assets.Sounds.GAS, 1f, 0.8f );
		Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.7f, 0.9f );
		for (int n : PathFinder.NEIGHBOURS8){
			CellEmitter.get( owner.pos + n ).burst( Speck.factory( Speck.STEAM ), 4 );
			Char ch = Actor.findChar( owner.pos + n );
			if (ch == null || ch == owner || !ch.isAlive() || ch.alignment == owner.alignment
					|| ch.alignment == Char.Alignment.NEUTRAL) continue;
			ch.damage( Random.NormalIntRange( DRMin(), DRMax() ), this );
			if (ch.isAlive()){
				Ballistica knock = new Ballistica( ch.pos, ch.pos + n, Ballistica.MAGIC_BOLT );
				if (knock.dist > 0) WandOfBlastWave.throwChar( ch, knock, 2, false, true, this );
			}
		}
		Buff.prolong( owner, Haste.class, HASTE_TURNS );
	}

	@Override
	public String status() {
		return pressure + "/" + PRESSURE_MAX;
	}

	@Override
	public String desc() {
		return super.desc() + "\n\n" + Messages.get( this, "gauge", pressure, PRESSURE_MAX );
	}

	private static final String PRESSURE = "pressure";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( PRESSURE, pressure );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		pressure = bundle.getInt( PRESSURE );
	}

	@Override
	public ItemSprite.Glowing glowing() {
		ItemSprite.Glowing g = super.glowing();
		return g != null ? g : Gacha.LEGEND_GLOW;
	}
}
