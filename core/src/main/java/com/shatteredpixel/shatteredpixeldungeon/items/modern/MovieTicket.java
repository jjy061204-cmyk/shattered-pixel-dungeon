/*
 * Shattered Pixel Dungeon 모드: 영화관 관람권
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.modern;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bless;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Recharging;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.journal.Catalog;
import com.shatteredpixel.shatteredpixeldungeon.levels.ModernLevel;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndTitledMessage;
import com.watabou.noosa.Game;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Callback;
import com.watabou.utils.Random;

import java.util.ArrayList;

//영화 관람권: 현대 도시 영화관 매표소에서 삼. 상영관 안에서 쓰면 영화 한 편을 봄.
//장르(오늘 상영작 넷 중 하나)마다 효과가 다름
// 0 액션: 방어막 (최대 체력의 1/4)
// 1 코미디: 체력 30% 회복
// 2 공포: 경험치 조금
// 3 SF: 마법 막대 충전 (20턴)
//그리고 장르마다 '~의 여운' 버프(MovieAfterglow)가 붙음
public class MovieTicket extends Item {

	public static final String AC_WATCH = "WATCH";

	private static final float TIME_TO_WATCH = 10f;

	{
		image = ItemSpriteSheet.MOVIE_TICKET;
		stackable = true;
		defaultAction = AC_WATCH;
		bones = false;
	}

	@Override
	public ArrayList<String> actions( Hero hero ) {
		ArrayList<String> actions = super.actions( hero );
		actions.add( AC_WATCH );
		return actions;
	}

	@Override
	public void execute( Hero hero, String action ) {
		super.execute( hero, action );
		if (!action.equals( AC_WATCH )) return;

		if (!(Dungeon.level instanceof ModernLevel) || !((ModernLevel) Dungeon.level).inTheater( hero.pos )) {
			GLog.w( Messages.get( this, "not_here" ) );
			return;
		}
		watch( hero );
	}

	public void watch( final Hero hero ){
		detach( hero.belongings.backpack );
		Catalog.countUse( getClass() );
		Sample.INSTANCE.play( Assets.Sounds.READ );

		final int genre = Random.Int( 4 );
		switch (genre){
			case 0:
				Buff.affect( hero, Barrier.class ).setShield( Math.max( 5, hero.HT / 4 ) );
				Buff.prolong( hero, Bless.class, 20f );
				break;
			case 1:
				ModernEffects.heal( hero, 0.30f );
				break;
			case 2:
				hero.earnExp( Math.max( 5, hero.maxExp() / 5 ), getClass() );
				break;
			default:
				Buff.affect( hero, Recharging.class, 20f );
				break;
		}
		//영화의 여운 (도시를 나온 뒤 300턴, 한 번에 하나)
		com.shatteredpixel.shatteredpixeldungeon.actors.buffs.MovieAfterglow.watched( hero, genre );
		hero.spendAndNext( TIME_TO_WATCH );

		Game.runOnRenderThread( new Callback() {
			@Override
			public void call() {
				GameScene.show( new WndTitledMessage( new ItemSprite( ItemSpriteSheet.MOVIE_TICKET ),
						Messages.get( MovieTicket.class, "title_" + genre ),
						Messages.get( MovieTicket.class, "story_" + genre ) + "\n\n" + Messages.get( MovieTicket.class, "effect_" + genre ) ) );
			}
		} );
	}

	@Override
	public boolean isUpgradable() {
		return false;
	}

	@Override
	public boolean isIdentified() {
		return true;
	}

	@Override
	public int value() {
		return 30 * quantity;
	}
}
