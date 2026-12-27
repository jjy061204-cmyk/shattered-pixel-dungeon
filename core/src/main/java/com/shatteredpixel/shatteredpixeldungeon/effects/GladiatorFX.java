/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 검투사의 연계 기술 이펙트 (12-28, 사용자 요청: 너무 화려하거나 이질적이지 않게)
 *  원작의 베인 자국과 먼지 같은 희고 짧은 도트만 씀 (effects/gladiator, tools/art-src/gladiator/fx.py)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Combo;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.watabou.utils.PointF;

public class GladiatorFX {

	private static boolean seen( CharSprite s ){
		return s != null && s.visible && s.parent != null;
	}

	//기술이 적에게 닿는 순간. beat: 격노가 이어질 때 몇 번째 타격인지 (획이 번갈아 엇갈림)
	public static void strike( Combo.ComboMove move, CharSprite from, CharSprite to, int beat ){
		if (!seen( to ) || from == null) return;
		PointF at = to.center(), c = from.center();
		float dx = at.x - c.x, dy = at.y - c.y;
		switch (move){
			case CLOBBER:
				new ArcaneBowFX( Assets.Effects.GLAD_CLOBBER, 40, 7, 0.04f, at, dx, dy ).plain();
				break;
			case SLAM:
				new ArcaneBowFX( Assets.Effects.GLAD_SLAM, 0, 48, 8, 0.045f, at, 1, 1 ).plain();
				break;
			case PARRY:
				new ArcaneBowFX( Assets.Effects.GLAD_RIPOSTE, 48, 7, 0.036f, at, dx, dy ).plain();
				break;
			case CRUSH:
				new ArcaneBowFX( Assets.Effects.GLAD_CRUSH, 0, 64, 9, 0.055f, at, 1, 1 ).plain();
				break;
			case FURY:
				new ArcaneBowFX( Assets.Effects.GLAD_FURY, ArcaneBowFX.rowOf( dx, dy ) + (beat % 2 == 0 ? 0 : ArcaneBowFX.ROWS), 40, 5, 0.035f, at, dx, dy ).plain();
				break;
		}
	}

	//받아넘기는 순간: 막은 쪽에서 튀는 짧은 불똥
	public static void guard( CharSprite hero, CharSprite foe ){
		if (!seen( hero ) || foe == null) return;
		PointF c = hero.center(), f = foe.center();
		float dx = f.x - c.x, dy = f.y - c.y, d = Math.max( 1f, (float) Math.sqrt( dx * dx + dy * dy ) );
		new ArcaneBowFX( Assets.Effects.GLAD_GUARD, 32, 6, 0.04f, new PointF( c.x + dx / d * 5, c.y + dy / d * 5 ), dx, dy ).plain();
	}
}
