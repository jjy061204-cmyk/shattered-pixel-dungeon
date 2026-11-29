/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 흡혈 군주의 그림자 (그림자 군단·그림자 미끼)
 *  - 군주와 똑같은 모습·이름·체력 표시. 한 대만 맞아도 흩어짐
 *  - 밝은 칸에 들어서면 그대로 타 사라짐
 *  - 어두운 칸에서 베어 흩으면 그 피가 군주에게 돌아감
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Amok;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Charm;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Sleep;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Terror;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.levels.VampireCastle;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.VampireCastleSprites;
import com.watabou.noosa.audio.Sample;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.watabou.utils.Random;

public class VampireShade extends Mob {

	{
		spriteClass = VampireCastleSprites.VampireLord.class;

		HP = HT = 1;
		defenseSkill = 15;
		EXP = 0;
		maxLvl = -2;

		properties.add( Property.UNDEAD );
		properties.add( Property.BOSS_MINION );

		state = HUNTING;
	}

	@Override
	public int damageRoll() {
		return Random.NormalIntRange( 5, 9 );
	}

	@Override
	public int attackSkill( Char target ) {
		return 20;
	}

	@Override
	public int drRoll() {
		return super.drRoll() + Random.NormalIntRange( 0, 10 );
	}

	@Override
	public String name() {
		return Messages.get( VampireLord.class, "name" );
	}

	@Override
	public String description() {
		return Messages.get( VampireLord.class, "desc" );
	}

	@Override
	protected boolean act() {
		//밝은 칸에 들어서면 타 사라짐
		if (VampireCastle.isLit( pos )){
			if (sprite != null) sprite.showStatus( CharSprite.WARNING, Messages.get( this, "burn" ) );
			vanish();
			return true;
		}
		return super.act();
	}

	@Override
	public void damage( int dmg, Object src ) {
		if (dmg <= 0 || isInvulnerable( src.getClass() )){
			super.damage( dmg, src );
			return;
		}
		//어둠 속에서 흩어진 그림자의 피는 군주에게 돌아감
		if (!VampireCastle.isLit( pos )){
			for (Mob m : Dungeon.level.mobs){
				if (m instanceof VampireLord && m.isAlive()){
					int heal = Math.min( 5, m.HT - m.HP );
					if (heal > 0){
						m.HP += heal;
						if (m.sprite != null) m.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( heal ), FloatingText.HEALING );
					}
				}
			}
		}
		if (sprite != null) sprite.showStatus( CharSprite.NEUTRAL, Messages.get( this, "fake" ) );
		vanish();
	}

	public void vanish(){
		if (sprite != null && Dungeon.level.heroFOV[pos]){
			CellEmitter.get( pos ).burst( ShadowParticle.UP, 10 );
			Sample.INSTANCE.play( Assets.Sounds.PUFF );
		}
		destroy();
		if (sprite != null) sprite.killAndErase();
	}

	{
		immunities.add( Sleep.class );
		immunities.add( Terror.class );
		immunities.add( Charm.class );
		immunities.add( Amok.class );
	}
}
