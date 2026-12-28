/*
 * Pixel Dungeon
 * Copyright (C) 2012-2015 Oleg Dolya
 *
 * Shattered Pixel Dungeon
 * Copyright (C) 2014-2026 Evan Debenham
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <http://www.gnu.org/licenses/>
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.ShatteredPixelDungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.TimekeepersHourglass;
import com.shatteredpixel.shatteredpixeldungeon.plants.Swiftthistle;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.Image;

public class Levitation extends FlavourBuff {
	
	{
		type = buffType.POSITIVE;
	}

	public static final float DURATION	= 20f;
	
	@Override
	public boolean attachTo( Char target ) {
		if (super.attachTo( target )) {
			target.flying = true;
			Roots.detach( target, Roots.class );
			return true;
		} else {
			return false;
		}
	}
	
	@Override
	public void detach() {
		//모드: 다른 부유 효과(핏빛 강하 등)가 아직 남아 있으면 내려앉지 않음
		if (otherFlight()){
			super.detach();
			target.flying = true;
			return;
		}
		target.flying = false;
		super.detach();
		//only press tiles if we're current in the game screen
		if (ShatteredPixelDungeon.scene() instanceof GameScene) {
			Dungeon.level.occupyCell(target );
		}
	}

	//모드: 구름(부유 표시)을 쓰는지. 뱀파이어의 핏빛 날개는 구름 대신 날개를 그림
	protected boolean showsClouds(){
		return true;
	}

	//모드: 걸려 있는 부유 효과(핏빛 날개 포함) 가운데 가장 늦게 끝나는 것
	public static Levitation longest( Char ch ){
		Levitation best = null;
		for (Levitation l : ch.buffs( Levitation.class )){
			if (best == null || l.cooldown() > best.cooldown()) best = l;
		}
		return best;
	}

	protected boolean otherFlight(){
		if (target == null) return false;
		for (Levitation l : target.buffs( Levitation.class )){
			if (l != this) return true;
		}
		//날아다니는 동료를 타고 있으면 부유의 물약이 끝나도 떨어지지 않음
		com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.tamer.BeastRide.Riding ride
				= target.buff( com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.tamer.BeastRide.Riding.class );
		if (ride != null && ride.flies()) return true;
		return false;
	}

	//used to determine if levitation is about to end
	public boolean detachesWithinDelay(float delay){
		if (Swiftthistle.TimeBubble.of(target) != null){
			return false;
		}

		if (target.buff(TimekeepersHourglass.timeFreeze.class) != null){
			return false;
		}

		return cooldown() < delay;
	}
	
	@Override
	public int icon() {
		return BuffIndicator.LEVITATION;
	}

	@Override
	public void tintIcon(Image icon) {
		icon.hardlight(1f, 2.1f, 2.5f);
	}

	@Override
	public float iconFadePercent() {
		return Math.max(0, (DURATION - visualcooldown()) / DURATION);
	}
	
	@Override
	public void fx(boolean on) {
		if (on && !showsClouds()) return;
		if (on) target.sprite.add(CharSprite.State.LEVITATING);
		else {
			boolean clouds = false;
			for (Levitation l : target.buffs( Levitation.class )){
				if (l != this && l.showsClouds()) clouds = true;
			}
			if (!clouds) target.sprite.remove(CharSprite.State.LEVITATING);
		}
	}
}
